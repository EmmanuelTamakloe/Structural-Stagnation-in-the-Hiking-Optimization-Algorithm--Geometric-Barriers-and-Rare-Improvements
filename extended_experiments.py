"""Expanded checkpoint brackets, dense-mode diagnostic and measurable exits."""
from pathlib import Path
from time import perf_counter
import numpy as np
import pandas as pd
from scipy.special import logsumexp, gammaln
from scipy.stats import beta
from dynamic_experiments import modes, state_bounds
from concurrent.futures import ProcessPoolExecutor
import os
import os
OUT=Path(os.environ.get('HOA_RESULTS_DIR', str(Path(__file__).resolve().parent / 'results'))).resolve()
OUT.mkdir(parents=True, exist_ok=True)
# Reuse the identical long-double marginal grid and scaled positive direct
# convolution from the original notebook. FFT has absolute roundoff near
# 1e-16, unsuitable for tails at 1e-120 without an error-controlled fallback.
def discrete_logs(z,s,mn,h,K):
    # Vectorized CDF evaluation for each marginal. Long double helps near tiny slack.
    d=len(z); z=z.astype(np.longdouble); s=s.astype(np.longdouble); mn=mn.astype(np.longdouble)
    grid=np.arange(K+1,dtype=np.longdouble)*np.longdouble(h)/K
    rad=np.sqrt(mn[:,None]+grid[None,:])
    left=-np.longdouble('1.9')-rad; right=-np.longdouble('1.9')+rad
    left=np.where(left<=-2,-np.inf,left); right=np.where(right>=-1,np.inf,right)
    den=np.where(s==0,1,s)[:,None]
    t1=(left-z[:,None])/den; t2=(right-z[:,None])/den
    F=np.maximum(0,np.minimum(1,np.maximum(t1,t2))-np.maximum(0,np.minimum(t1,t2)))
    F=np.where(s[:,None]==0,(z[:,None]>=left)&(z[:,None]<=right),F)
    # At t=0 the minimum may be attained on a plateau. Small rounding artifacts
    # cannot be ruled out: these are numerical bounds, not directed-rounding certificates.
    F=np.maximum.accumulate(np.clip(F,0,1),axis=1)
    masses=np.concatenate((F[:,:1],np.diff(F,axis=1)),axis=1).astype(float)
    return masses
def conv_log(mass, K, upper=False):
    p=np.array([1.]); logscale=0.
    for row in mass:
        q=np.r_[row[0]+row[1],row[2:]] if upper else row[:K]
        # Divide each kernel by its maximum to avoid underflow.
        c=q.max()
        if c==0:return -np.inf
        p=np.convolve(p,q/c)[:K]; m=p.max()
        if m==0:return -np.inf
        p/=m; logscale+=np.log(c)+np.log(m)
    return min(0.,logscale+np.log(p.sum()))
def grid_one(job):
    model,t,run=job
    snap=np.load(OUT / 'checkpoint_states.npz')
    X=snap[f'{model}{t}x'][run].astype(np.longdouble)
    B=snap[f'{model}{t}b'][run].astype(np.longdouble)
    N,d=X.shape
    threshold=np.longdouble(snap[f'{model}{t}f'][run].min())-np.longdouble('1e-12')
    V,A=modes('D' if model=='HOA-paper' else 'R')
    sums=[-np.inf,-np.inf]; K=256
    for v,alpha in zip(V,A):
        z=X+np.longdouble(v); s=B-alpha*X
        l=np.clip(np.minimum(z,z+s),-2,-1); u=np.clip(np.maximum(z,z+s),-2,-1)
        a=np.longdouble('-1.9')
        mn=np.maximum(np.maximum(l-a,a-u),0)**2
        h=threshold-mn.sum(1)
        for i in np.flatnonzero(h+1e-13>0):
            if h[i]>1e-13:
                mass=discrete_logs(z[i],s[i],mn[i],h[i]-1e-13,K)
                sums[0]=np.logaddexp(sums[0],conv_log(mass,K))
            mass=discrete_logs(z[i],s[i],mn[i],h[i]+1e-13,K)
            sums[1]=np.logaddexp(sums[1],conv_log(mass,K,True))
    norm=np.log(N*len(V))
    assert sums[0]<=sums[1]+1e-6
    return dict(model=model,t=t,run=run,K=K,log10_lower=(sums[0]-norm)/np.log(10),log10_upper=(sums[1]-norm)/np.log(10))
def full_grid():
    jobs=[(m,t,r) for m in ['HOA-paper','HOA-code'] for t in [200,2000] for r in range(60)]
    # Previously evaluated seeds reused exactly, with newly calculated 48 per row.
    old=pd.read_csv(OUT / 'rare_boundary_convolution.csv').query('K==256')
    jobs=[j for j in jobs if j[2]%5]
    rows=old.to_dict('records')
    with ProcessPoolExecutor(max_workers=min(6,os.cpu_count() or 1)) as ex:
        for i,row in enumerate(ex.map(grid_one,jobs,chunksize=1),1):
            rows.append(row)
            if i%24==0: print('grid new states',i,flush=True)
    df=pd.DataFrame(rows).sort_values(['model','t','run'])
    assert len(df)==240
    df.to_csv(OUT / 'full_grid26.csv',index=False)
    summary=[]
    for (m,t),g in df.groupby(['model','t']):
        q=g[np.isfinite(g.log10_lower)&np.isfinite(g.log10_upper)]
        summary.append(dict(model=m,t=t,n=len(g),finite=len(q),finite_upper=int(np.isfinite(g.log10_upper).sum()),lo=q.log10_lower.median(),hi=q.log10_upper.median(),width=(q.log10_upper-q.log10_lower).median()))
    pd.DataFrame(summary).to_csv(OUT / 'full_grid26_summary.csv',index=False)
    print(pd.DataFrame(summary).to_string(index=False),flush=True)

def trajectory(d,domain,seed,s=1980):
    l,u,a=(-2.,-1.,-1.9) if domain=='shifted' else (-100.,100.,0.)
    rng=np.random.default_rng(seed);v,A=modes('D'); N=30
    x=rng.uniform(l,u,(N,d)); f=((x-a)**2).sum(1)
    for t in range(s):
        b=x[f.argmin()];ix=rng.integers(len(v),size=N)
        y=np.clip(x+v[ix,None]+rng.random(x.shape)*(b-A[ix,None]*x),l,u)
        fy=((y-a)**2).sum(1); ac=fy<f
        x[ac]=y[ac];f[ac]=fy[ac]
    return x,f,rng,l,u,a

def calibration():
    rows=[]
    v,A=modes('D')
    for domain in ['shifted','centered']:
      for d in [30,100]:
        for r in range(12):
            x,f,_,l,u,a=trajectory(d,domain,261000+d*100+r)
            b=x[f.argmin()]; N=len(x)
            logu,logl,*_=state_bounds(x,b,f,v,A,l,u,a,eta=0)
            U=np.exp(logu); L=np.exp(logl)
            rng=np.random.default_rng(262000+d*100+r)
            # 4000 independent one-generation draws from each fixed state;
            # 200 disjoint groups of 20 are independent first-exit experiments.
            events=[]
            for _ in range(40):
                ix=rng.integers(len(v),size=(100,N))
                y=np.clip(x[None,:,:]+v[ix,None]+rng.random((100,N,d))*(b-A[ix,None]*x),l,u)
                events.extend((((y-a)**2).sum(2)<f).any(1))
            ev=np.array(events); nw=ev.reshape(-1,20).any(1)
            rows.append(dict(domain=domain,d=d,run=r,one_hits=int(ev.sum()),one_n=len(ev),exit_hits=int(nw.sum()),exit_n=len(nw),lower=L,upper=U,exit_lower=-np.expm1(20*np.log1p(-L)) if L<1 else 1,exit_upper=-np.expm1(20*np.log1p(-U)) if U<1 else 1))
            print('calibration',domain,d,r,nw.sum(),round(rows[-1]['exit_upper'],5),flush=True)
    df=pd.DataFrame(rows);df.to_csv(OUT / 'exit_calibration26.csv',index=False)
    out=[]
    for (dom,d),g in df.groupby(['domain','d']):
        out.append(dict(domain=dom,d=d,states=len(g),one_hits=g.one_hits.sum(),one_n=g.one_n.sum(),exit_hits=g.exit_hits.sum(),exit_n=g.exit_n.sum(),mean_exit_lower=g.exit_lower.mean(),mean_exit_upper=g.exit_upper.mean(),mean_one_upper=g.upper.mean(),max_excess=(g.exit_hits/g.exit_n-g.exit_upper).max()))
    pd.DataFrame(out).to_csv(OUT / 'exit_calibration26_summary.csv',index=False)
    print(pd.DataFrame(out).to_string(index=False),flush=True)

def dense_proxy(x,f,l,u,a):
    """Leading local CDF power/atom approximation, not a bound."""
    v,A=modes('D'); b=x[f.argmin()]; M=len(v); N,d=x.shape
    logs=[]; ks=[]; nus=[]; slacks=[]; ratios=[]; n_atom=[]
    for st in range(0,M,12):
        z=(x[None,:,:]+v[st:st+12,None,None]).reshape(-1,d)
        s=(b[None,None,:]-A[st:st+12,None,None]*x).reshape(-1,d)
        rawlo=np.minimum(z,z+s);rawhi=np.maximum(z,z+s)
        lo=np.clip(rawlo,l,u);hi=np.clip(rawhi,l,u)
        delta=np.maximum(np.maximum(lo-a,a-hi),0);h=f.min()-1e-12-(delta**2).sum(1)
        I=np.flatnonzero(h>0)
        if not len(I):continue
        lo,hi,delta,h,rawlo,rawhi,s=lo[I],hi[I],delta[I],h[I],rawlo[I],rawhi[I],s[I]
        den=np.where(s!=0,abs(s),1)
        const=lo==hi
        q=np.where((lo==l)&(a<=lo),np.clip((l-rawlo)/den,0,1),0)+np.where((hi==u)&(a>=hi),np.clip((rawhi-u)/den,0,1),0)
        q=np.where(const,1,q)
        continuous=q==0
        nu=np.where(delta>0,1.,.5)
        coeff=np.where(delta>0,1/(2*np.maximum(delta,1e-300)*den),np.where((lo<a)&(a<hi),2.,1.)/den)
        nu=np.where(continuous,nu,0.)
        # Leading volume for independent CDFs c_j z^nu_j, atomic mass q_j.
        with np.errstate(divide='ignore'):
            lp=(np.where(continuous,np.log(coeff)+gammaln(1+nu),np.log(q))).sum(1)+nu.sum(1)*np.log(h)-gammaln(1+nu.sum(1))
        for i in range(len(I)):
            logs.append(min(0.,lp[i]));ks.append(int((~const[i]).sum()));nus.append(nu[i].sum());slacks.append(h[i]);n_atom.append(int(((q[i]>0)&(~const[i])).sum()))
    if not logs:return -np.inf,0,0,0,0
    imax=np.argmax(logs)
    return min(0,logsumexp(logs)-np.log(M)),ks[imax],nus[imax],slacks[imax],n_atom[imax]
def dense_audit():
    rows=[]; v,A=modes('D')
    for d in [30,100,300,1000]:
        for r in range(4):
            x,f,rng,l,u,a=trajectory(d,'shifted',1851500+d*10+r)
            for t in range(1980,2000):
                p,k,nu,h,atoms=dense_proxy(x,f,l,u,a)
                rows.append(dict(d=d,run=r,t=t,log_proxy=p,k=k,nu_sum=nu,h=h,atoms=atoms))
                b=x[f.argmin()]; ix=rng.integers(len(v),size=len(x))
                y=np.clip(x+v[ix,None]+rng.random(x.shape)*(b-A[ix,None]*x),l,u)
                fy=((y-a)**2).sum(1);ac=fy<f;x[ac]=y[ac];f[ac]=fy[ac]
            print('dense',d,r,flush=True)
    df=pd.DataFrame(rows);df.to_csv(OUT / 'dense_proxy26.csv',index=False)
    orig=pd.read_csv(OUT / 'dynamic_trajectory_generations.csv').query("method=='D' and domain=='shifted'")
    df=df.merge(orig[['d','run','t','log_upper']],on=['d','run','t'],validate='one_to_one')
    r=df.groupby(['d','run']).agg(proxy=('log_proxy',lambda x:logsumexp(x)/np.log(10)),upper=('log_upper',lambda x:logsumexp(x)/np.log(10)),k=('k','median'),nu=('nu_sum','median'),h=('h','median'),atoms=('atoms','median')).reset_index()
    s=r.groupby('d').median(numeric_only=True).drop(columns='run').reset_index()
    r.to_csv(OUT / 'dense_proxy26_runs.csv',index=False);s.to_csv(OUT / 'dense_proxy26_summary.csv',index=False);print(s.to_string(index=False),flush=True)
