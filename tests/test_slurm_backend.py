"""Slurm backend: script generation and the exit-75 self-resubmission chain (fake sbatch)."""

import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import slurm_backend as sb  # noqa: E402


class SlurmBackendTest(unittest.TestCase):
    def test_chain_until_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            bindir = tmp / "bin"; bindir.mkdir()
            log = tmp / "sbatch.log"
            fake = bindir / "sbatch"   # runs the script synchronously, like an instant scheduler
            fake.write_text(f'#!/bin/bash\necho "${{@: -1}}" >> {log}\nbash "${{@: -1}}"\n')
            fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
            wd = tmp / "run"; done = wd / "complete.json"
            counter = tmp / "calls"
            # fake simulation: exit 75 twice, then write the completion marker
            prog = tmp / "prog.sh"
            prog.write_text(f'n=$(( $(cat {counter} 2>/dev/null || echo 0) + 1 )); echo $n > {counter}\n'
                            f'[[ $n -lt 3 ]] && exit 75\necho ok > {done}\nexit 0\n')
            cfg = sb.load_config(Path("/nonexistent"), {"modules": [], "max_continuations": 10})
            rows = [{"out": str(wd)}]
            env = os.environ.copy(); env["PATH"] = f"{bindir}:{env['PATH']}"
            old = os.environ["PATH"]; os.environ["PATH"] = env["PATH"]
            try:
                n = sb.submit_rows_slurm(rows, env_of=lambda r: {"CVU_X": "1"}, command=["bash", str(prog)],
                                         workdir_of=lambda r: wd, done_of=lambda r: done,
                                         label=lambda r: "job", cfg=cfg)
            finally:
                os.environ["PATH"] = old
            self.assertEqual(n, 1)
            self.assertTrue(done.is_file())
            self.assertEqual(counter.read_text().strip(), "3")
            self.assertEqual((wd / "slurm" / "continuations").read_text().strip(), "2")
            self.assertEqual(len(log.read_text().splitlines()), 3)
            text = (wd / "slurm" / "job.sh").read_text()
            self.assertIn("#SBATCH --gres=gpu:l40s:1", text)
            self.assertIn("export CVU_RUNTIME=6000", text)
            # complete rows are skipped
            self.assertEqual(sb.submit_rows_slurm(rows, env_of=lambda r: {}, command=["true"],
                                                  workdir_of=lambda r: wd, done_of=lambda r: done,
                                                  label=lambda r: "job", cfg=cfg, dry_run=True), 0)

    def test_continuation_cap(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); bindir = tmp / "bin"; bindir.mkdir()
            fake = bindir / "sbatch"; fake.write_text('#!/bin/bash\nbash "${@: -1}"\n')
            fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
            wd = tmp / "run"
            cfg = sb.load_config(Path("/nonexistent"), {"modules": [], "max_continuations": 4})
            old = os.environ["PATH"]; os.environ["PATH"] = f"{bindir}:{old}"
            try:
                sb.submit_rows_slurm([{}], env_of=lambda r: {}, command=["bash", "-c", "exit 75"],
                                     workdir_of=lambda r: wd, done_of=lambda r: wd / "done",
                                     label=lambda r: "j", cfg=cfg)
            finally:
                os.environ["PATH"] = old
            self.assertEqual((wd / "slurm" / "continuations").read_text().strip(), "4")

    def _chain(self, tmp, command, squeue_out="", squeue_left=""):
        """Write job.sh with fake sbatch (logs, does not run) and fake squeue."""
        bindir = tmp / "bin"; bindir.mkdir(exist_ok=True)
        log = tmp / "sbatch.log"
        (bindir / "sbatch").write_text(f'#!/bin/bash\necho "$@" >> {log}\n')
        (bindir / "squeue").write_text(
            "#!/bin/bash\n"
            f'if [[ "$*" == *"-o %L"* ]]; then echo "{squeue_left}"; else printf "{squeue_out}"; fi\n')
        for f in ("sbatch", "squeue"):
            (bindir / f).chmod(0o755)
        wd = tmp / "run"
        cfg = sb.load_config(Path("/nonexistent"), {"modules": [], "max_continuations": 4})
        old = os.environ["PATH"]; os.environ["PATH"] = f"{bindir}:{old}"
        try:
            sb.submit_rows_slurm([{}], env_of=lambda r: {}, command=command,
                                 workdir_of=lambda r: wd, done_of=lambda r: wd / "done",
                                 label=lambda r: "j", cfg=cfg)
        finally:
            os.environ["PATH"] = old
        log.write_text("")                       # forget the initial submission
        env = dict(os.environ, PATH=f"{bindir}:{os.environ['PATH']}",
                   SLURM_JOB_ID="500", SLURM_JOB_NAME="chainname",
                   CHAIN_WAIT_STEPS="2", CHAIN_WAIT_SLEEP="0.2")
        return wd / "slurm" / "job.sh", log, env

    def test_older_running_job_of_chain_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); ran = tmp / "ran"
            job, log, env = self._chain(tmp, ["bash", "-c", f"echo x >> {ran}"], squeue_out="499 R\\n500 R\\n")
            out = subprocess.run(["bash", str(job)], capture_output=True, text=True, env=env)
            self.assertEqual(out.returncode, 0)
            self.assertIn("still running after the wait", out.stdout)
            self.assertFalse(ran.exists())
            # a NEWER running copy means this one is a stale Slurm requeue: it exits at once
            # (the newer one waits for it, so two jobs starting together still keep one)
            job, log, env = self._chain(tmp, ["bash", "-c", f"echo x >> {ran}"], squeue_out="501 R\\n")
            out = subprocess.run(["bash", str(job)], capture_output=True, text=True, env=env)
            self.assertIn("stale requeue", out.stdout)
            self.assertFalse(ran.exists())
            self.assertEqual(log.read_text().strip(), "")
            # no other job of the chain: it runs
            job, log, env = self._chain(tmp, ["bash", "-c", f"echo x >> {ran}"], squeue_out="")
            subprocess.run(["bash", str(job)], capture_output=True, text=True, env=env)
            self.assertTrue(ran.exists())

    def test_no_resubmit_when_chain_already_queued(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            job, log, env = self._chain(tmp, ["bash", "-c", "exit 75"], squeue_out="600 PD\\n")
            out = subprocess.run(["bash", str(job)], capture_output=True, text=True, env=env)
            self.assertIn("already queued", out.stdout)
            self.assertEqual(log.read_text().strip(), "")

    def _signalled(self, left):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            # the simulation gets SIGTERM (as on preemption), checkpoints and exits 75
            prog = "trap 'exit 75' TERM; sleep 5 & wait"
            job, log, env = self._chain(tmp, ["bash", "-c", prog], squeue_left=left)
            p = subprocess.Popen(["bash", str(job)], stdout=subprocess.PIPE, text=True, env=env,
                                 start_new_session=True)
            import time, signal; time.sleep(1.0)
            os.killpg(p.pid, signal.SIGTERM)         # Slurm signals every process of the job
            out, _ = p.communicate(timeout=20)
            return out, log.read_text().strip()

    def test_preempted_job_does_not_resubmit(self):
        out, log = self._signalled("1:20:00")
        self.assertIn("no resubmit", out)
        self.assertEqual(log, "")

    def test_walltime_sigterm_continues_chain(self):
        out, log = self._signalled("0:03:00")
        self.assertIn("wall-time limit", out)
        self.assertNotEqual(log, "")
    def test_parent_finishing_does_not_end_chain(self):
        """The parent is still RUNNING for a moment when its continuation starts."""
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp); ran = tmp / "ran"; flag = tmp / "parent_gone"
            job, log, env = self._chain(tmp, ["bash", "-c", f"echo x >> {ran}"])
            # fake squeue: parent 499 listed as running until the flag file appears
            sq = tmp / "bin" / "squeue"
            sq.write_text("#!/bin/bash\n"
                          f'if [[ -f {flag} ]]; then exit 0; fi; printf "499 R\\n500 R\\n"\n')
            sq.chmod(0o755)
            env["CHAIN_WAIT_STEPS"] = "20"; env["CHAIN_WAIT_SLEEP"] = "0.2"
            p = subprocess.Popen(["bash", str(job)], stdout=subprocess.PIPE, text=True, env=env)
            import time; time.sleep(1.0); flag.write_text("")
            out, _ = p.communicate(timeout=30)
            self.assertTrue(ran.exists(), out)


if __name__ == "__main__":
    unittest.main()
