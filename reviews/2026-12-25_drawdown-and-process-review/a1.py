import json,sys,os
import numpy as np,pandas as pd
S=os.path.dirname(os.path.abspath(__file__))
D=json.load(open(S+'/dump.json'));T=json.load(open(S+'/pcc/data/trades.json'))
dates=D['dates'];ix={d:i for i,d in enumerate(dates)}
ec=D['ecY'];eq=pd.Series(ec['cumReturn'],ec['dates']);dd=pd.Series(ec['drawdown'],ec['dates'])
B={}
for s in D['bn']:
    y=D['bn'][s]['y'];x=pd.Series(y['cumReturn'],y['dates']);B[s]=(1+x[~x.index.duplicated(keep='last')].reindex(dates).ffill()/100)
P=(1+eq/100).reindex(dates).ffill()
eqn=pd.Series(D['nav'],dates)
# equity sleeve index
cf=np.array(D['cf']);nav=np.array(D['nav']);r=np.zeros(len(nav));r[1:]=(nav[1:]-cf[1:])/nav[:-1]-1
E=pd.Series(np.cumprod(1+r),dates)
W=[('YTD to peak',dates[0],'2026-09-07'),('Peak to trough','2026-09-07','2026-12-15'),('Trough to now','2026-12-15',dates[-1]),('3M','2026-09-24',dates[-1]),('Peak to now','2026-09-07',dates[-1]),('YTD',dates[0],dates[-1])]
for n,a,b in W:
    f=lambda s:(s[b]/s[a]-1)*100
    print(f"{n:16} book {f(P):7.2f} equity {f(E):7.2f} | STI {f(B['STI']):7.2f} SPX {f(B['SPX']):7.2f} BLEND {f(B['BLEND']):7.2f}")
print('monthly');
for m in range(8,13):
    k=[d for d in dates if d[:7]==f'2026-{m:02d}'];a=dates[ix[k[0]]-1];b=k[-1]
    print(m,*[f"{n} {(s[b]/s[a]-1)*100:6.2f}" for n,s in [('book',P),('eq',E),('STI',B['STI']),('SPX',B['SPX']),('BL',B['BLEND'])]],'navEq',round(eqn[b]))
for s in B:
    q=B[s];x=(q/q.cummax()-1);print(s,'maxDD',round(x.min()*100,2),x.idxmin(),'from',q[:x.idxmin()].idxmax())
def beta(a,b,s0,s1):
    x=P[s0:s1].iloc[::1];y=B['BLEND'][s0:s1]
    xw=x.iloc[::5].pct_change().dropna();yw=y.iloc[::5].pct_change().dropna();c=np.cov(xw,yw);return c[0,1]/c[1,1],xw.std()*np.sqrt(52),yw.std()*np.sqrt(52),np.corrcoef(xw,yw)[0,1]
print('beta pre',beta(0,0,dates[0],'2026-09-07'),'post',beta(0,0,'2026-09-07',dates[-1]))
print('dd threshold dates',{k:dd[(dd<-k)&(dd.index>'2026-09-07')].index[0] for k in (3,5,8,10,12,15)}, 'last dd',dd.iloc[-1])
# attribution
meta=D['meta'];Q=D['qty'];C=D['close'];fx=D['fxr']
def fxs(t):
    c=meta[t]['ccy'];return np.ones(len(dates)) if c=='SGD' else np.array(fx[c])
V={}
for t in Q:
    p=np.array([np.nan if v is None else v for v in C[t]],float);V[t]=np.nan_to_num(p*fxs(t))
trd={}
for t in T:trd.setdefault(t['t'],[]).append(t)
def pnl(t,a,b):
    ia,ib=ix[a],ix[b];q=np.array(Q[t],float);v=q*V[t];f=fxs(t);flow=0
    for x in trd.get(t,[]):
        if a<x['d']<=b:
            j=ix.get(x['d']); 
            if j is None:print('no date',x);continue
            flow+=(1 if x['a']=='B' else -1)*x['q']*x['p']*f[j]
    return v[ib]-v[ia]-flow
themes={}
for t in T:themes[t['t']]=t.get('th')
for p in D['pos']:themes[p['t']]=p['theme']
bk=json.load(open(S+'/pcc/data/book.json',encoding='utf8'))
for a,b in [('2026-09-07','2026-12-15'),('2026-09-24',dates[-1])]:
    R=pd.DataFrame([{'t':t,'th':themes.get(t) or meta[t].get('theme'),'pnl':pnl(t,a,b),'w0':Q[t][ix[a]]*V[t][ix[a]]/nav[ix[a]]*100,'ret':(V[t][ix[b]]/V[t][ix[a]]-1)*100 if V[t][ix[a]] else np.nan} for t in Q])
    R=R[(R.pnl.abs()>1)|(R.w0>0)].sort_values('pnl')
    print(a,b,'total',R.pnl.sum(),'nav0',nav[ix[a]],'n',(R.w0>0).sum(),'losers',(R.pnl<0).sum(),'winners',(R.pnl>0).sum())
    print(R.head(18).round(1).to_string());print(R.tail(8).round(1).to_string())
    g=R.groupby('th').agg(pnl=('pnl','sum'),w0=('w0','sum'),n=('t','count')).sort_values('pnl');print(g.head(12).round(1),g.tail(4).round(1))
    print('top5 loss share',R.pnl.head(5).sum()/R.pnl[R.pnl<0].sum(),'top10',R.pnl.head(10).sum()/R.pnl[R.pnl<0].sum())
