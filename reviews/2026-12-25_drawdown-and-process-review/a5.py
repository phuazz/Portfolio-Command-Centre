src=open(__file__.replace('a5.py','a4.py'),encoding='utf8').read().split("print('=====')")[0]
exec(src.replace("print(","(lambda *a,**k:None)(").replace('a4.py','a5.py'))
import datetime
H=json.load(open(S+'/pcc/data/history.json'));FXH=json.load(open(S+'/pcc/data/fx.json'))
def ser(y,k='ac',src=H):
    b=src[y]['history'];s=pd.Series([z.get(k) if z.get(k) is not None else z.get('c') for z in b],[datetime.datetime.fromtimestamp(z['d']+8*3600 if False else z['d'],datetime.timezone.utc).strftime('%Y-%m-%d') for z in b]).dropna();return s[~s.index.duplicated(keep='last')]
# A entry state, adjusted closes strictly BEFORE fill date
rows=[]
for x in T:
    if x['a']!='B' or x['t'] not in V or not('2026-01-02'<=x['d']<='2026-10-14'):continue
    j=ix[x['d']]
    if j+30>=len(dates):continue
    y=meta[x['t']].get('yf') or x.get('yf')
    if y not in H:continue
    s=ser(y);s=s[s.index<x['d']]
    if len(s)<200:rows.append(dict(t=x['t'],d=x['d'],ok=False));continue
    c=s.iloc[-1];n=x['q']*x['p']*fxs(x['t'])[j]
    ex=((x['q']*V[x['t']][j+30]/n)-(B['BLEND'].iloc[j+30]/B['BLEND'].iloc[j]))*100
    rows.append(dict(t=x['t'],d=x['d'],ok=True,up=c>s.rolling(200).mean().iloc[-1],up50=c>s.rolling(50).mean().iloc[-1],r3=(c/s.iloc[-4]-1)*100,r20=(c/s.iloc[-21]-1)*100,r60=(c/s.iloc[-61]-1)*100,hi=(c/s.iloc[-60:].max()-1)*100,ext=(c/s.rolling(50).mean().iloc[-1]-1)*100,x=ex))
A=pd.DataFrame(rows);print('entries',len(A),'usable',A.ok.sum());A=A[A.ok].copy()
A['state']=np.where(A.up==False,'below 200d',np.where(A.hi>-5,'uptrend, within 5% of 60d high',np.where(A.hi>-15,'uptrend, dip 5-15%','uptrend, dip >15%')))
f=lambda G:G.agg(n=('x','count'),med=('x','median'),mean=('x','mean'),beat=('x',lambda s:(s>0).mean()*100),tick=('t','nunique')).round(1)
print(f(A.groupby('state')));A['ob']=pd.cut(A.ext.astype(float),[-99,0,5,15,999]);print(f(A.groupby('ob',observed=True)));A['q3']=pd.cut(A.r3.astype(float),[-99,0,3,999]);print(f(A.groupby('q3',observed=True)))
print(A[['r3','r20','r60','hi','ext','x']].astype(float).corr(method='spearman')['x'].round(2));print(A[['r3','r20','r60','hi','ext']].astype(float).median().round(1))
# B diversification: random subsets of overseas lines at peak and now, equal weight, weekly returns Jun-Dec
for d in('2026-09-07',last):
    L=[t for t in FOR if Q[t][ix[d]]>0 and all(np.array(V[t][-130:])>0)]
    R=pd.DataFrame({t:V[t][-130:] for t in L}).iloc[::5].pct_change().dropna();Rx=R.drop(columns=[c for c in R if c=='MRNA.US'])
    rng=np.random.default_rng(1);o={}
    for k in(5,10,15,20,25,Rx.shape[1]):
        k=min(k,Rx.shape[1]);o[k]=round(np.mean([Rx[rng.choice(Rx.columns,k,replace=False)].mean(axis=1).std()*52**.5*100 for _ in range(400)]),1)
    print(d,'lines',len(L),'vol by n (ex MRNA)',o)
    sgw=pd.Series(sg.values[-130:]).iloc[::5].pct_change().dropna();fw=pd.Series(fo.values[-130:]).iloc[::5].pct_change().dropna();sx=B['SPX'].iloc[-130:].iloc[::5].pct_change().dropna()
    print('corr SG-overseas',round(np.corrcoef(sgw,fw)[0,1],2),'SG-SPX',round(np.corrcoef(sgw,sx)[0,1],2),'vols',[round(v.std()*52**.5*100,1) for v in(sgw,fw,sx)])
# C SG share of whole book
P0=pd.DataFrame(D['pos']);tot=P0.mv.sum();e=P0.t.isin(SG);print('total',round(tot),'SG equity%',P0.mv[e].sum()/tot*100,'ES3%',P0.mv[P0.t=='ES3'].sum()/tot*100,'STI ETFs%',P0.mv[P0.t.isin(['ES3','G3B'])].sum()/tot*100,'banks direct%',P0.mv[P0.t.isin(['D05','O39','U11'])].sum()/tot*100,'bonds%',P0.mv[P0.type=='Bond'].sum()/tot*100,'cash%',P0.mv[P0.type=='Cash'].sum()/tot*100,'SGD all%',P0.mv[P0.ccy=='SGD'].sum()/tot*100,'SG eq / eq',P0.mv[e].sum()/P0.mv[~P0.type.isin(['Bond','Cash'])].sum()*100)
pk='2026-09-07';sgpk=sum(Q[t][ix[pk]]*V[t][ix[pk]] for t in SG);print('at peak SG eq',round(sgpk),'of eq',sgpk/nav[ix[pk]])
# D ladder on 50/50 blend, long history
es=ser('ES3.SI');s2=ser('S27.SI');u=ser('USDSGD=X',src=FXH)
al=sorted(set(es.index)|set(s2.index));es=es.reindex(al).ffill();sx=(s2.reindex(al).ffill()*u.reindex(sorted(set(al)|set(u.index))).ffill().bfill().reindex(al))
Z=pd.DataFrame({'e':es,'s':sx}).dropna();print('hist',Z.index[0],Z.index[-1],len(Z),'big jumps',(Z.pct_change().abs()>.12).sum().to_dict(),'fx first',u.index[0])
rb=.5*Z.pct_change().sum(axis=1);rb.iloc[0]=0
for n,q in(('ES3',Z.e),('SPX SGD',Z.s),('5050',(1+rb).cumprod())):print(n,'CAGR',round(((q.iloc[-1]/q.iloc[0])**(252/len(q))-1)*100,1),'maxDD',round((q/q.cummax()-1).min()*100,1),(q/q.cummax()-1).idxmin())
def run(steps,re,beta=1.1,cost=.002,cashr=.02,delay=1,r=rb):
    # steps: [(dd,exposure)]; signal from UNLEVERED reference index (always invested), acted next close
    ref=(1+beta*r).cumprod();pk=ref.cummax();ma=ref.rolling(200).mean();lo=None;ex=1.;W=[1.];E=[1.];pend=[1.]*delay;tr=0
    low=1e9;tgt=1.
    for i in range(1,len(r)):
        ne=pend.pop(0);c=abs(ne-ex)*cost;tr+=abs(ne-ex)>1e-9;ex=ne
        W.append(W[-1]*(1+ex*beta*r.iloc[i]+(1-ex)*cashr/252-c));E.append(ex)
        d=ref.iloc[i]/pk.iloc[i]-1
        want=1.
        for a,b in steps:
            if d<=-a:want=b
        if want<tgt:tgt=want;low=ref.iloc[i]
        elif tgt<1:
            low=min(low,ref.iloc[i])
            if re=='bounce5' and ref.iloc[i]>=low*1.05:tgt=1.;pk=pk.copy();pk.iloc[i:]=np.maximum.accumulate(ref.iloc[i:].values)
            if re=='ma200' and ref.iloc[i]>ma.iloc[i]:tgt=1.;pk=pk.copy();pk.iloc[i:]=np.maximum.accumulate(ref.iloc[i:].values)
            if re=='newhigh' and d>=-.02:tgt=1.
        pend.append(tgt)
    w=pd.Series(W,r.index);return ((w.iloc[-1]**(252/len(w))-1)*100,(w/w.cummax()-1).min()*100,np.mean(E)*100,tr,w)
base=run([],'none');print('hold',[round(v,2) for v in base[:4]])
for nm,st in {'-6:75':[(.06,.75)],'-8:75':[(.08,.75)],'-10:75':[(.10,.75)],'-6:75,-10:50':[(.06,.75),(.10,.5)],'-8:75,-12:50':[(.08,.75),(.12,.5)],'-10:75,-15:50':[(.10,.75),(.15,.5)]}.items():
    for re in('bounce5','ma200','newhigh'):
        a=run(st,re);k=a[2]/100;c=run([],'n',beta=1.1*k);hx=lambda w,a_,b_:(w[:b_].iloc[-1]/w[:a_].iloc[-1]-1)*100
        print(f"{nm:14}{re:8} CAGR {a[0]:5.2f} DD {a[1]:6.1f} avgexp {a[2]:4.0f} trades {a[3]:3d} | same avg exposure static: CAGR {c[0]+ (1-k)*2:5.2f} DD {c[1]:6.1f} | 2020 {hx(a[4],'2020-01-15','2020-12-31'):5.1f} 2022 {hx(a[4],'2021-12-31','2022-12-31'):5.1f}")
print('hold 2020/2022',(base[4][:'2020-12-31'].iloc[-1]/base[4][:'2020-01-15'].iloc[-1]-1)*100,(base[4][:'2022-12-31'].iloc[-1]/base[4][:'2021-12-31'].iloc[-1]-1)*100)
# 200d filter on blend
ref=(1+1.1*rb).cumprod();m=(ref>ref.rolling(200).mean()).shift(2).fillna(True)
for lowx in(.75,.5):
    exx=np.where(m,1,lowx);w=pd.Series(np.cumprod(1+exx*1.1*rb.values+(1-exx)*.02/252-np.abs(np.diff(exx,prepend=1))*.002),rb.index);print('200d',lowx,'CAGR',round((w.iloc[-1]**(252/len(w))-1)*100,2),'DD',round((w/w.cummax()-1).min()*100,1),'avgexp',exx.mean().round(2),'flips',(np.abs(np.diff(exx))>0).sum())
q=ref/ref.cummax()-1
for th in(.05,.06,.08,.10):
    inn=False;ep=[]
    for i,v in enumerate(q):
        if not inn and v<=-th:inn=True;mn=v
        elif inn:
            mn=min(mn,v)
            if v>=-.005:inn=False;ep.append(mn)
    if inn:ep.append(mn)
    ep=np.array(ep);print('episodes past',th,len(ep),'reached -10%',(ep<=-.10).sum(),'-15%',(ep<=-.15).sum(),'median trough',np.median(ep).round(3))
