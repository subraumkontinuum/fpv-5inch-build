import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import signal
import sys
# Usage: python site-tools/noise_plots.py <tamed.csv> <wild.csv>  (CSV files from blackbox_decode)
OUT='docs/images/'
cols=['time (us)']+[f'gyroADC[{i}]' for i in range(3)]+[f'gyroUnfilt[{i}]' for i in range(3)]+[f'motor[{i}]' for i in range(4)]+[f'eRPM[{i}]' for i in range(4)]
def load(f):
    d=pd.read_csv(f,skipinitialspace=True,usecols=lambda c:c.strip() in cols); d.columns=[c.strip() for c in d.columns]
    d['m']=((d[[f'motor[{i}]' for i in range(4)]].mean(axis=1)-158)/(2047-158)*100).clip(lower=0)
    d['hz']=d[[f'eRPM[{i}]' for i in range(4)]].mean(axis=1)*100/7/60
    return d
T=load(sys.argv[1]); W=load(sys.argv[2]); fs=2028
BLUE,ORANGE,TXT,SEC,GRID='#257de0','#f47230','#191919','#666666','#eeeeee'
def style(a):
    for s in ['top','right']: a.spines[s].set_visible(False)
    for s in ['left','bottom']: a.spines[s].set_color('#cccccc')
    a.tick_params(colors=SEC,labelsize=9); a.grid(axis='y',color=GRID,lw=0.8); a.set_axisbelow(True)
# Fig 1: spectra
fly=T['m']>8; f0=T.loc[fly,'hz'].median()
fig,ax=plt.subplots(3,1,figsize=(10,7.6),sharex=True,dpi=150)
for i,(a,n) in enumerate(zip(ax,['Roll','Pitch','Yaw'])):
    u=T.loc[fly,f'gyroUnfilt[{i}]'].values; g=T.loc[fly,f'gyroADC[{i}]'].values
    fu,pu=signal.welch(u-u.mean(),fs,nperseg=2048); fg,pg=signal.welch(g-g.mean(),fs,nperseg=2048)
    a.plot(fu,10*np.log10(pu),color=ORANGE,lw=1.4); a.plot(fg,10*np.log10(pg),color=BLUE,lw=1.4)
    for k in (1,2,3):
        a.axvline(f0*k,color='#9c9c9c',lw=0.8,ls='--')
    a.text(0.995,0.92,n,transform=a.transAxes,ha='right',va='top',color=TXT,fontsize=10,fontweight='bold')
    a.set_ylabel('dB (°/s)²/Hz',color=SEC,fontsize=9); style(a); a.set_xlim(0,1000); a.set_ylim(-60,25)
for k in (1,2,3): ax[0].text(f0*k+6,21,f'{k}× motor\n{f0*k:.0f} Hz',color=SEC,fontsize=8,va='top')
ax[2].set_xlabel('Frequency (Hz)',color=SEC,fontsize=10)
from matplotlib.lines import Line2D
fig.suptitle('Gyro noise in hover: before and after the filters',x=0.06,ha='left',y=0.985,fontsize=13,color=TXT,fontweight='bold')
fig.text(0.06,0.943,f'Blackbox 2026-12-24, 6 min hover, logged at {fs} Hz · motor speed ≈ {f0*60:,.0f} rpm ({f0:.0f} Hz)',color=SEC,fontsize=9)
fig.legend([Line2D([],[],color=ORANGE,lw=2),Line2D([],[],color=BLUE,lw=2)],['Raw gyro (unfiltered)','After filters (what the PID loop sees)'],loc='upper left',bbox_to_anchor=(0.055,0.93),frameon=False,fontsize=9.5,ncol=2,labelcolor=TXT)
fig.tight_layout(rect=(0,0,1,0.89)); fig.savefig(OUT+'gyro-noise-spectrum.png',facecolor='white'); plt.close()
# Fig 2: noise vs throttle heatmap (raw roll+pitch)
nper=256; bins=np.arange(0,62,4); Fq=None; acc=np.zeros((len(bins)-1,nper//2+1)); cnt=np.zeros(len(bins)-1); hz=[[] for _ in bins[:-1]]
for D in (T,W):
    for i in (0,1):
        x=D[f'gyroUnfilt[{i}]'].values; mm=D['m'].values; hh=D['hz'].values
        for s in range(0,len(x)-nper,nper//2):
            seg=x[s:s+nper]; mv=mm[s:s+nper].mean(); b=np.searchsorted(bins,mv)-1
            if b<0 or b>=len(cnt) or mv<6: continue
            Fq,p=signal.periodogram(seg-seg.mean(),fs,window='hann'); acc[b]+=p; cnt[b]+=1; hz[b].append(hh[s:s+nper].mean())
ok=cnt>20; P=10*np.log10(acc[ok]/cnt[ok][:,None]+1e-9); cent=(bins[:-1]+2)[ok]
fig,a=plt.subplots(figsize=(10,5.2),dpi=150)
im=a.pcolormesh(cent,Fq,P.T,cmap='Blues',shading='nearest',vmin=-30,vmax=15)
mh=[np.median(h) for h,o in zip(hz,ok) if o]
for k in (1,2,3): a.plot(cent,np.array(mh)*k,color='#191919',lw=1,ls='--')
a.text(cent[-1]+0.3,mh[-1]*1,'1×',color=TXT,fontsize=8,va='center'); a.text(cent[-1]+0.3,mh[-1]*2,'2×',color=TXT,fontsize=8,va='center'); a.text(cent[-1]+0.3,mh[-1]*3,'3×',color=TXT,fontsize=8,va='center')
a.set_ylim(0,1000); a.set_xlabel('Motor output (%)',color=SEC); a.set_ylabel('Frequency (Hz)',color=SEC)
for s in ['top','right']: a.spines[s].set_visible(False)
a.tick_params(colors=SEC,labelsize=9)
cb=fig.colorbar(im,ax=a,pad=0.02); cb.set_label('Raw gyro noise, dB',color=SEC,fontsize=9); cb.ax.tick_params(colors=SEC,labelsize=8); cb.outline.set_visible(False)
fig.suptitle('Where the noise sits: frequency vs. motor output',x=0.07,ha='left',y=0.98,fontsize=13,color=TXT,fontweight='bold')
fig.text(0.07,0.915,'Raw gyro roll + pitch, both flights of 2026-12-24 · dashed = motor frequency and harmonics from bidirectional DShot',color=SEC,fontsize=9)
fig.tight_layout(rect=(0,0,1,0.9)); fig.savefig(OUT+'gyro-noise-vs-throttle.png',facecolor='white')
print('f0',f0,'bins',cent,'mh',np.round(mh))
