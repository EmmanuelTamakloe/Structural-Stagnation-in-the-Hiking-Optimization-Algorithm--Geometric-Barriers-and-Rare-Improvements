from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import logsumexp, erf, erfcx
import matplotlib.pyplot as plt
import os
OUT=Path(os.environ.get('HOA_RESULTS_DIR', str(Path(__file__).resolve().parent / 'results'))).resolve()
OUT.mkdir(parents=True, exist_ok=True)
ETA=1e-12
def modes(method):
    angle=np.arange(51,dtype=float)
    if method=='D': angle=np.deg2rad(angle)
    speed=6*np.exp(-3.5*np.abs(np.tan(angle)+.05))
    A=3 if method=='D' else 2
    return np.repeat(speed,A),np.tile(np.arange(1,A+1),51)

def logprob(p):
    with np.errstate(divide='ignore'): return np.log(p)

def rectangle(lo,hi,a,mn,slack,z,s,l,u):
    rad=np.sqrt(np.maximum(mn+slack,0))
    left=np.where(a-rad<=l,-np.inf,a-rad)
    right=np.where(a+rad>=u,np.inf,a+rad)
    den=np.where(s!=0,s,1)
    t1=(left-z)/den; t2=(right-z)/den
    p=np.clip(np.minimum(1,np.maximum(t1,t2))-np.maximum(0,np.minimum(t1,t2)),0,1)
    return np.where(s==0,(z>=left)&(z<=right),p)

def mode_brackets(z,s,l,u,a,threshold):
    # One row per independent-coordinate mode. Real-arithmetic inequalities;
    # floating point slack padded conservatively on each side.
    n,d=z.shape
    rawlo=np.minimum(z,z+s); rawhi=np.maximum(z,z+s)
    lo=np.clip(rawlo,l,u); hi=np.clip(rawhi,l,u)
    delta=np.maximum(np.maximum(lo-a,a-hi),0)
    mn=delta**2
    # Numerical tolerance scales with objective; not directed rounding.
    pad=1e-13*np.maximum(1,np.abs(threshold))
    h=threshold-mn.sum(1)
    upper=np.full(n,-np.inf); lower=upper.copy()
    feasible=(h+pad>0)&(threshold>0)
    if not feasible.any(): return upper,lower,0,0,0
    I=np.flatnonzero(feasible)
    zz=z[I]; ss=s[I]; aa=rawlo[I]; bb=rawhi[I]; ll=lo[I]; uu=hi[I]; dd=delta[I]; mm=mn[I]
    L=np.abs(ss); den=np.where(L>0,L,1)
    pp=np.broadcast_to(pad,h.shape)[I]; hp=h[I]+pp; hm=h[I]-pp
    atomlo=np.clip((l-aa)/den,0,1); atomhi=np.clip((bb-u)/den,0,1)
    cont=(uu-ll)/den
    const=(ll==uu)
    branch=np.where((ll<a)&(a<uu),2.,1.)
    el=np.maximum((l-a)**2-mm,0); eu=np.maximum((u-a)**2-mm,0)
    best=logprob(rectangle(ll,uu,a,mm,hp[:,None],zz,ss,l,u)).sum(1)
    active=(~const).sum(1)
    for c in [.015625,.0625,.25,1.,4.]:
        lam=(c*np.maximum(active,1)/hp)[:,None]
        # Continuous segment integral <= half Gaussian per branch and <=
        # exponential-linear integral for target outside interval.
        integral=branch*np.sqrt(np.pi)/(2*np.sqrt(lam)*den)
        with np.errstate(divide='ignore',over='ignore'):
            lin=1/(2*lam*dd*den)
        integral=np.minimum(np.minimum(cont,integral),lin)
        root=np.sqrt(lam)
        width=uu-ll
        outside=(dd>0)|(a<=ll)|(a>=uu)
        # Exact Gaussian integral, atom masses handled separately.
        outer=erfcx(root*dd)-np.exp(-lam*width*(2*dd+width))*erfcx(root*(dd+width))
        inner=erf(root*(a-ll))+erf(root*(uu-a))
        exact=np.maximum(0,np.where(outside,outer,inner))*np.sqrt(np.pi)/(2*root*den)
        # Protect near cancellation in the special-function evaluation.
        exact+=1e-14*np.sqrt(np.pi)/(root*den)
        integral=np.minimum(integral,exact)
        mgf=atomlo*np.exp(-lam*el)+atomhi*np.exp(-lam*eu)+integral
        mgf=np.where(const,1.,np.minimum(1.,mgf))
        best=np.minimum(best,lam[:,0]*hp+logprob(mgf).sum(1))
    upper[I]=np.minimum(0,best)
    J=np.flatnonzero(hm>0)
    if len(J):
        probs=rectangle(ll[J],uu[J],a,mm[J],hm[J,None]/(2*d),zz[J],ss[J],l,u)
        lower[I[J]]=logprob(probs).sum(1)
    assert np.all(lower<=upper+1e-7)
    return upper,lower,len(I),int(np.sum(active)),int(np.sum((~const)&(dd>0)))

def state_bounds(x,b,g,v,A,l,u,a,eta=ETA):
    N,d=x.shape; M=len(v)
    # chunk across modes; all agents/modes included
    up=[]; low=[]; count=active=exterior=0
    for start in range(0,M,12):
        w=v[start:start+12]; alpha=A[start:start+12]
        z=(x[None,:,:]+w[:,None,None]).reshape(-1,d)
        s=(b[None,None,:]-alpha[:,None,None]*x[None,:,:]).reshape(-1,d)
        cutoff=np.tile(g,len(w)) if np.ndim(g) else g
        p,q,k,ac,ex=mode_brackets(z,s,l,u,a,cutoff-eta)
        up.extend(p); low.extend(q); count+=k; active+=ac; exterior+=ex
    # generation union upper, independent product lower >= max agent lower
    logu=min(0.,logsumexp(up)-np.log(M))
    logl=max(logsumexp(np.array(low).reshape(M,N),axis=0)-np.log(M))
    return logu,logl,count/(M*N),active/max(1,count*d),exterior/max(1,active)

def future_envelope(x,g,v,A,l,u,a):
    # Uniform future bound from the nondecreasing coordinate minimum,
    # using the exact same mode-bracketing engine on the lower-envelope proxy.
    if u>0: return np.nan,np.nan
    m=x.min(0)
    z=m[None,:]+v[:,None]
    s=np.broadcast_to((A[:,None]-1)*(-u),z.shape)
    # proxy target = a, but negative residuals must be truncated to zero
    # by replacing the box lower endpoint with a (projection is monotone).
    p,_,_,_,_=mode_brackets(z,s,a,u,a,g-ETA)
    logu=min(0.,logsumexp(p)-np.log(len(v))+np.log(len(x)))
    floor=np.maximum(np.clip(m+v.min(),l,u)-a,0)**2
    return logu,float(floor.sum()/g if g>0 else np.inf)

# Fixed, unselected seed streams, 4 variants/domain settings and four dimensions.
# All 20 consecutive generations audited after 1980 burn-in steps.
def experiment():
    rows=[]
    for method in ['D','R']:
      v,A=modes(method)
      for domain,l,u,a in [('shifted',-2.,-1.,-1.9),('centered',-100.,100.,0.)]:
        for d in [30,100,300,1000]:
          for run in range(4):
            rng=np.random.default_rng(1851500+d*10+run)
            N=30;x=rng.uniform(l,u,(N,d));f=np.sum((x-a)**2,axis=1)
            for t in range(2000):
                b=x[f.argmin()].copy();g=f.min()
                if t==1980:
                    exit_log=state_bounds(x,b,f,v,A,l,u,a,eta=0.)[0]
                if t>=1980:
                    logu,logl,eligible,active,exterior=state_bounds(x,b,g,v,A,l,u,a)
                    env,ratio=future_envelope(x,g,v,A,l,u,a)
                ix=rng.integers(len(v),size=N)
                y=np.clip(x+v[ix,None]+rng.random(x.shape)*(b-A[ix,None]*x),l,u)
                fy=np.sum((y-a)**2,axis=1)
                accept=fy<f; gain=float(g-min(g,fy.min()))
                x=np.where(accept[:,None],y,x); f=np.minimum(f,fy)
                if t>=1980:
                    rows.append(dict(method=method,domain=domain,d=d,run=run,t=t,gap=g,gain=gain,hit=int(gain>ETA),accepted=int(accept.sum()),log_upper=logu,log_lower=logl,eligible=eligible,active_fraction=active,exterior_fraction=exterior,log_future_upper=env,envelope_ratio=ratio,initial_exit_log_upper=exit_log))
            print(method,domain,d,run,'hits',sum(r['hit'] for r in rows[-20:]),'max log upper',round(max(r['log_upper'] for r in rows[-20:]),3),flush=True)
            pd.DataFrame(rows).to_csv(OUT/'dynamic_trajectory_generations.csv',index=False)
    return pd.DataFrame(rows)

def summarize(df):
    runs=[]
    for keys,g in df.groupby(['method','domain','d','run']):
        g=g.sort_values('t'); first=g.hit.to_numpy().nonzero()[0]
        stopped=g.iloc[:first[0]+1] if len(first) else g
        runs.append(dict(zip(['method','domain','d','run'],keys))|dict(hit=int(bool(len(first))),hits=g.hit.sum(),accepted=g.accepted.sum(),sum_upper=np.exp(logsumexp(stopped.log_upper)),sum_lower=np.exp(logsumexp(stopped.log_lower)),max_upper=np.exp(g.log_upper.max()),log10_sum_upper=logsumexp(stopped.log_upper)/np.log(10),log10_sum_lower=logsumexp(stopped.log_lower)/np.log(10),exit_upper=np.exp(g.initial_exit_log_upper.iloc[0]),future_upper=np.exp(g.log_future_upper.iloc[0]),active=g.active_fraction[g.eligible>0].median(),eligible=g.eligible.median(),gap=g.gap.iloc[-1]))
    r=pd.DataFrame(runs);r.to_csv(OUT/'dynamic_trajectory_runs.csv',index=False)
    s=r.groupby(['method','domain','d']).agg(runs=('run','size'),hit_runs=('hit','sum'),hits=('hits','sum'),accepts=('accepted','sum'),median_sum_U=('sum_upper','median'),max_sum_U=('sum_upper','max'),median_log10_sum_L=('log10_sum_lower','median'),median_exit_U=('exit_upper','median'),max_exit_U=('exit_upper','max'),median_future_U=('future_upper','median'),median_active=('active','median'),median_eligible=('eligible','median'),median_gap=('gap','median')).reset_index()
    s.to_csv(OUT/'dynamic_trajectory_summary.csv',index=False)
    print(s.to_string(index=False))
    return r,s
