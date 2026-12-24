import csv,glob,collections
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
rows=[]
for f in glob.glob('**/dyn_*.csv',recursive=True): rows+=list(csv.DictReader(open(f)))
short=lambda s:s.replace('NVIDIA ','').replace(' Blackwell Server Edition','').replace('RTX PRO 6000','RTX PRO 6000 BW')
devs=['H200','H200 NVL','RTX PRO 6000 BW','H100 PCIe','L40S','RTX A6000','A30','A10']
fig,axs=plt.subplots(1,4,figsize=(14,3.6),sharey=True)
for ax,eng in zip(axs,['A2','A1','B-heun','C']):
    for dv in devs:
        pts=sorted((int(r['L'])**3*int(r['B']),float(r['site_updates_per_s'])) for r in rows if short(r['device'])==dv and r['engine']==eng and r['dt'] in('0.05','0.005','0.025'))
        if pts: ax.plot([p[0]*4/2**20 for p in pts],[p[1]/1e9 for p in pts],'o-' if 'H200'==dv else '.-',lw=2.5 if dv=='H200' else 1,ms=3,label=dv)
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_title(f'engine {eng}'); ax.set_xlabel('field size L³·B (MiB, Float32)'); ax.grid(alpha=.3)
axs[0].set_ylabel('Gsite-updates/s'); axs[-1].legend(fontsize=7)
fig.tight_layout(); fig.savefig('dyn_gpu_compare.pdf'); fig.savefig('dyn_gpu_compare.png',dpi=130)
