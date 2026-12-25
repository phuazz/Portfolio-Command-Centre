src=open(__file__.replace('a7.py','a5.py'),encoding='utf8').read().split('# A entry state')[0]
exec(src.replace("print(","(lambda *a,**k:None)(").replace("'a5.py'","'a7.py'"))
import math
bl=B['BLEND'];H30=30
def fwd(t,j,p0=None):
    a=V[t][j] if p0 is None else p0
    return ((V[t][j+H30]/a)-(bl.iloc[j+H30]/bl.iloc[j]))*100
rows=[];first={}
buys=[x for x in T if x['a']=='B' and x['t'] in V and '2026-01-02'<=x['d']<='2026-10-14']
sells=sorted(x['d'] for x in T if x['a']=='S')
for x in sorted(buys,key=lambda x:x['d']):
    t=x['t'];j=ix[x['d']]
    if j+H30>=len(dates):continue
    y=meta[t].get('yf') or x.get('yf')
    if y not in H:continue
    s=ser(y);s=s[s.index<x['d']]
    if len(s)<200:continue
    c=s.iloc[-1];r1=s.pct_change();d=s.diff().iloc[-14:];g=d.clip(lower=0).mean();l=-d.clip(upper=0).mean()
    lo,hi=s.iloc[-252:].min(),s.iloc[-252:].max()
    n=x['q']*x['p']*fxs(t)[j]
    bk20=(P.iloc[j-1]/P.iloc[max(0,j-21)]-1)*100
    rows.append(dict(t=t,d=x['d'],vol=r1.iloc[-60:].std()*252**.5*100,maxday=r1.iloc[-20:].max()*100,rsi14=100-100/(1+g/l) if l>0 else 100,
      ext200=(c/s.rolling(200).mean().iloc[-1]-1)*100,r120=(c/s.iloc[-121]-1)*100,r250=(c/s.iloc[-min(250,len(s))]-1)*100,pos52=(c-lo)/(hi-lo)*100,
      offhi52=(c/hi-1)*100,ma50slope=(s.rolling(50).mean().iloc[-1]/s.rolling(50).mean().iloc[-21]-1)*100,bookprev20=bk20,
      mktprev20=(bl.iloc[j-1]/bl.iloc[max(0,j-21)]-1)*100,buys5=sum(1 for z in buys if 0<=j-ix[z['d']]<=5),held=float(Q[t][j-1]>0),
      themeheld=float(sum(Q[k][j-1]>0 for k in Q if themes.get(k)==themes.get(t) and k!=t)),overseas=float(t not in SG),size=n,x=fwd(t,j,n/x['q']),m=x['d'][:7]))
A=pd.DataFrame(rows);print('n',len(A),'median',A.x.median().round(1),'mean',A.x.mean().round(1),'beat',(A.x>0).mean().round(2))
F=[c for c in A.columns if c not in('t','d','x','m')]
rng=np.random.default_rng(7);ds=A.d.values;ud=np.unique(ds)
rho=A[F].astype(float).corrwith(A.x,method='spearman')
# max-|rho| permutation: shuffles outcomes, gives family-wise bar over all measures
mx=[A[F].astype(float).rank().corrwith(pd.Series(rng.permutation(A.x.values)).rank()).abs().max() for _ in range(2000)]
print('features',len(F),'family-wise 5% bar |rho|',round(np.quantile(mx,.95),2));print(rho.sort_values().round(2).to_string())
for f in ['vol','ext200','r120','offhi52','overseas','held']:
    q=pd.qcut(A[f],3,duplicates='drop') if A[f].nunique()>3 else A[f];print(A.groupby(q,observed=True).x.agg(['count','median','mean',lambda s:(s>0).mean()*100]).round(1))
print(A.groupby('m').x.agg(['count','median','mean']).round(1))
# placebo 1: same names, random entry dates within the entry window (close to close)
lo,hi=1,ix['2026-10-14']
real=np.array([fwd(t,ix[d]) for t,d in zip(A.t,A.d)]);ok=np.isfinite(real);print('close-to-close real median/mean/beat',np.median(real[ok]).round(1),real[ok].mean().round(1),(real[ok]>0).mean().round(2))
valid={t:[j for j in range(lo,hi+1) if V[t][j]>0 and V[t][j+H30]>0] for t in set(A.t)}
def sim(fn,N=1500):
    o=np.array([[np.median(z),z.mean(),(z>0).mean()] for z in (np.array(fn()) for _ in range(N))]);return o
def rep(n,o):
    k=[np.median(real[ok]),real[ok].mean(),(real[ok]>0).mean()];print(n,'placebo avg med/mean/beat',o.mean(0).round(2),'share of placebos at or below real',[(o[:,i]<=k[i]).mean().round(3) for i in range(3)])
rep('same names, any date',sim(lambda:[fwd(t,rng.choice(valid[t])) for t in A.t]))
def sh():
    # common shift per name of -40..+40 sessions
    o=[]
    for t,d in zip(A.t,A.d):
        c=[j for j in valid[t] if 0<abs(j-ix[d])<=40];o.append(fwd(t,rng.choice(c)) if c else fwd(t,ix[d]))
    return o
rep('same names, within 40 sessions',sim(sh))
# before v after: same name return 30 sessions before entry minus blend
pre=np.array([((V[t][ix[d]]/V[t][ix[d]-30])/(bl.iloc[ix[d]]/bl.iloc[ix[d]-30])-1)*100 for t,d in zip(A.t,A.d) if ix[d]>=31 and V[t][ix[d]-30]>0]);print('excess 30 sessions BEFORE entry median/mean',np.median(pre).round(1),pre.mean().round(1),'n',len(pre))
for h in(5,10,20,30,40):
    z=np.array([((V[t][ix[d]+h]/V[t][ix[d]])-(bl.iloc[ix[d]+h]/bl.iloc[ix[d]]))*100 for t,d in zip(A.t,A.d) if ix[d]+h<len(dates)]);print('horizon',h,np.median(z).round(1),z.mean().round(1),(z>0).mean().round(2))
# skew: contribution
z=np.sort(A.x.values)[::-1];print('top5 mean contribution',z[:5].round(0),'mean ex top5',z[5:].mean().round(1))
# loser holding
print('--- beta series')
def b(k,step=3):
    x=np.log(P).diff(step);y=np.log(bl).diff(step);return x.rolling(k).cov(y)/y.rolling(k).var(),x.rolling(k).corr(y)
b60,c60=b(60);x=np.log(P).diff();y=np.log(bl).diff();res=x-b60.shift(1).fillna(1)*y;rc=res.rolling(30).sum()*100
for d in ['2026-05-29','2026-06-30','2026-07-31','2026-08-31','2026-09-07','2026-09-24','2026-09-30','2026-10-14','2026-10-30','2026-11-05','2026-11-20','2026-11-30','2026-12-15',dates[-1]]:
    print(d,'beta60',round(b60[d],2),'corr',round(c60[d],2),'unexplained30d',round(rc[d],1),'dd',round(dd.get(d,np.nan),1))
z=res['2026-09-08':];print('since peak unexplained',round(z.sum()*100,1),'market part',round((x-res)['2026-09-08':].sum()*100,1),'total log',round(x['2026-09-08':].sum()*100,1))
print('beta range YTD',b60.min().round(2),b60.idxmin(),b60.max().round(2),b60.idxmax());pr=rc.dropna();print('days unexplained30 below -3:',list(pr[pr<-3].index[:3]),(pr<-3).sum(),'min',pr.min().round(1),pr.idxmin())
Lz=ix[dates[-1]]-30
for w in(0,1,2,5,10,15,20):
    z=np.array([fwd(t,ix[d]+w) for t,d in zip(A.t,A.d) if ix[d]+w<=Lz]);print('wait',w,len(z),np.median(z).round(1),z.mean().round(1),(z>0).mean().round(2))
o=[]
for _ in range(1500):
    z=[]
    for t,d in zip(A.t,A.d):
        c=[j for j in range(ix[d]+3,min(ix[d]+41,Lz+1)) if V[t][j]>0];z.append(fwd(t,rng.choice(c)) if c else np.nan)
    z=np.array(z);k=np.isfinite(z);o.append([np.median(z[k]),z[k].mean(),np.median(real[k]),real[k].mean()])
o=np.array(o);print('later placebo',o.mean(0).round(2),(o[:,0]<=o[:,2]).mean(),(o[:,1]<=o[:,3]).mean())
for x in T:
    if x['t'] in V and x['d'] in ix and V[x['t']][ix[x['d']]]>0:
        r=x['p']*fxs(x['t'])[ix[x['d']]]/V[x['t']][ix[x['d']]]
        if r>1.3 or r<.77:print('MISMATCH',x['t'],x['d'],x['a'],x['q'],round(r,2))
q=pd.qcut(A.vol,3);print((A.x*A['size']/100).groupby(q,observed=True).sum().round(0).to_dict())
