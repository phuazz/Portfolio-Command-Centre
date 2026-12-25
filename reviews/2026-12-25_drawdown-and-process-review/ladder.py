import json,os,sys,datetime as dt,numpy as np,pandas as pd
S=os.path.dirname(os.path.abspath(__file__))
def L(n):
    r=json.load(open(f'{S}/yf/{n}.json'))['chart']['result'][0];off=r['meta']['gmtoffset']
    a=r['indicators'].get('adjclose',[{}])[0].get('adjclose') or r['indicators']['quote'][0]['close']
    s=pd.Series(a,[dt.datetime.fromtimestamp(t+off,dt.timezone.utc).strftime('%Y-%m-%d') for t in r['timestamp']]).dropna();return s[~s.index.duplicated(keep='last')]
e,p,f=L('ES3.SI'),L('SPY'),L('SGD=X')
def clean(s,n,k):
    # drop a print that moves >k and reverses to within 3% of the prior level on the next bar
    v=s.copy();bad=[]
    for i in range(1,len(s)-1):
        a,b,c=s.iloc[i-1],s.iloc[i],s.iloc[i+1]
        if abs(b/a-1)>k and abs(c/a-1)<.03:bad.append((s.index[i],round(b/a-1,3)))
    print(n,s.index[0],len(s),'bad',bad[:12],len(bad),'max|r|',s.pct_change().abs().nlargest(4).round(3).to_dict());return v
e=clean(e,'ES3',.07);p=clean(p,'SPY',.08);f=clean(f,'FX',.03)
d=sorted(set(e.index)|set(p.index));Z=pd.DataFrame({'e':e.reindex(d).ffill(),'s':(p.reindex(d).ffill()*f.reindex(sorted(set(d)|set(f.index))).ffill().reindex(d))}).dropna()
print(Z.index[0],Z.index[-1],len(Z));rb=Z.pct_change().mean(axis=1).fillna(0)
yrs=(dt.date.fromisoformat(Z.index[-1])-dt.date.fromisoformat(Z.index[0])).days/365.25;A=len(Z)/yrs
st=lambda w:((w.iloc[-1]/w.iloc[0])**(1/yrs)*100-100,(w/w.cummax()-1).min()*100)
for n,q in(('ES3',Z.e),('SPY SGD',Z.s),('5050',(1+rb).cumprod())):print(n,[round(v,1) for v in st(q)])
def run(steps,re,beta=1.,cost=.002,cr=.015,lag=1,r=rb,static=None):
    R=r.values*beta;ref=np.cumprod(1+R);n=len(R);ma=pd.Series(ref).rolling(200).mean().values
    ex=1. if static is None else static;tg=ex;pend=[ex]*(lag);pk=ref[0];low=None;W=[1.];E=[ex];tr=0
    for i in range(1,n):
        # exposure earned on bar i was fixed at close i-1 from a signal at close i-1-lag
        W.append(W[-1]*(1+ex*R[i]+(1-ex)*cr/A));E.append(ex)
        ne=pend.pop(0)
        if abs(ne-ex)>1e-9:W[-1]*=1-abs(ne-ex)*cost;tr+=1
        ex=ne;pk=max(pk,ref[i]);dd=ref[i]/pk-1;w=1.
        if static is None:
            for a,b in steps:
                if dd<=-a:w=b
            if w<tg:tg=w;low=ref[i]
            elif tg<1:
                low=min(low,ref[i])
                if (re=='bounce' and ref[i]>=low*1.05) or (re=='ma200' and ref[i]>ma[i]) or (re=='recover' and dd>=-.03):
                    tg=1.;pk=ref[i] if re!='recover' else pk
        pend.append(tg)
    return pd.Series(W,r.index),np.mean(E),tr
if __name__=='__main__':
    H,_,_=run([],'');print('HOLD',[round(v,1) for v in st(H)])
    per=[('2007-10-01','2009-12-31'),('2011-05-01','2012-12-31'),('2015-04-01','2016-12-31'),('2020-01-15','2020-12-31'),('2022-01-01','2022-12-31'),('2026-08-15','2026-12-24')]
    def pr(w):
        o=[]
        for a,b in per:
            x=w[a:b];o.append(f"{(x.iloc[-1]/x.iloc[0]-1)*100:5.1f}/{(x/x.cummax()-1).min()*100:5.1f}")
        return ' '.join(o)
    print('ret/DD by',per);print('HOLD'.ljust(46),pr(H))
    cfg={'8:75':[(.08,.75)],'6:75,10:50':[(.06,.75),(.10,.5)],'8:75,12:50':[(.08,.75),(.12,.5)],'10:75,15:50':[(.10,.75),(.15,.5)],'10:60':[(.10,.6)],'20:50':[(.20,.5)]}
    n=0
    for k,s in cfg.items():
        for re in('bounce','ma200','recover'):
            w,x,t=run(s,re);a=st(w);h,_,_=run([],'',static=x);b=st(h);n+=1
            print(f"{k:12}{re:8} {a[0]:5.2f} {a[1]:6.1f} exp {x*100:3.0f} tr {t:3d} | static {b[0]:5.2f} {b[1]:6.1f} |",pr(w))
    print('configs',n)
    # 200d overlay
    for lo in(.75,.5):
        ref=(1+rb).cumprod();ma=ref.rolling(200).mean();on=((ref>ma)|ma.isna()).astype(float);xx=on.where(on==1,lo).shift(2).fillna(1);w=(1+xx*rb+(1-xx)*.015/A-xx.diff().abs().fillna(0)*.002).cumprod();a=st(w);h,_,_=run([],'',static=xx.mean());b=st(h);print('200d',lo,[round(v,2) for v in a],'exp',round(xx.mean()*100),'flips',(xx.diff().abs()>0).sum(),'static',[round(v,2) for v in b],pr(w))
    q=((1+rb).cumprod());q=q/q.cummax()-1;ep=[];inn=False
    for v in q:
        if not inn and v<=-.05:inn=True;m=v
        elif inn:
            m=min(m,v)
            if v>=-1e-9:inn=False;ep.append(m)
    if inn:ep.append(m)
    ep=np.array(ep);print('episodes',{t:int((ep<=-t).sum()) for t in(.05,.06,.08,.10,.12,.15,.20)})
    # timing test: random/shifted ladder exposure
    for k,re in(('8:75,12:50','ma200'),('8:75,12:50','recover'),('10:75,15:50','bounce')):
        pass

    print('--- from 2010');r2=rb['2010-01-01':].copy();r2.iloc[0]=0;y2=(dt.date.fromisoformat(r2.index[-1])-dt.date.fromisoformat(r2.index[0])).days/365.25
    s2=lambda w:(round((w.iloc[-1])**(1/y2)*100-100,2),round((w/w.cummax()-1).min()*100,1))
    print('HOLD',s2(run([],'',r=r2)[0]))
    for k,s in cfg.items():
        for re in('bounce','ma200','recover'):
            w,x,t=run(s,re,r=r2);h,_,_=run([],'',r=r2,static=x);print(k.ljust(12),re.ljust(8),s2(w),'exp',round(x*100),'tr',t,'static',s2(h))
    D=json.load(open(S+'/dump.json'))['ecY'];b=pd.Series(D['dailyReturn'],D['dates']);print('--- own book 2026, HOLD',round((np.prod(1+b)-1)*100,1),D['maxDrawdown'])
    for k,s in cfg.items():
        for re in('ma200','recover'):
            # 200d average not available on a one-year path early on; NaN comparison is False
            w,x,t=run(s,re,r=b);print(k.ljust(12),re.ljust(8),'YTD',round((w.iloc[-1]-1)*100,1),'DD',round((w/w.cummax()-1).min()*100,1),'since peak',round((w.iloc[-1]/w['2026-09-07']-1)*100,1),'tr',t)
