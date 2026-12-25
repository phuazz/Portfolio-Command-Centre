exec(open(__file__.replace('a4.py','base.py'),encoding='utf8').read().replace("print(","(lambda *a,**k:None)("))
last=dates[-1]
acct=lambda t:(bk['meta'].get(t,{}) or {}).get('account') or ('CDP' if meta[t]['ccy']=='SGD' else 'Brokerage')
SG=[t for t in Q if meta[t]['ccy']=='SGD' and t not in('S27','ICU','D07','YYY','GLS')]
FOR=[t for t in Q if t not in SG]
def sleeve(L):
    v=sum(np.array(Q[t],float)*V[t] for t in L);c=np.zeros(len(dates))
    for t in L:
        f=fxs(t)
        for x in trd.get(t,[]):
            j=ix[x['d']];c[j]+=(1 if x['a']=='B' else -1)*x['q']*x['p']*f[j]
    r=np.zeros(len(v));r[1:]=(v[1:]-c[1:])/v[:-1]-1;return pd.Series(np.cumprod(1+r),dates),pd.Series(v,dates)
sg,sv=sleeve(SG);fo,fv=sleeve(FOR)
g=lambda s,a,b:round((s[b]/s[a]-1)*100,2)
for a,b in[('2026-09-07','2026-12-15'),('2026-09-24',last)]:
    print('pnl SG',round(sum(pnl(t,a,b)for t in SG)),'foreign',round(sum(pnl(t,a,b)for t in FOR)))
    ws=sv[a]/(sv[a]+fv[a]);print('Brinson: alloc',round((ws-.5)*(g(B['STI'],a,b)-g(B['SPX'],a,b)),2),'sel SG',round(ws*(g(sg,a,b)-g(B['STI'],a,b)),2),'sel F',round((1-ws)*(g(fo,a,b)-g(B['SPX'],a,b)),2))
    print('fx',{c:round((D['fxr'][c][ix[b]]/D['fxr'][c][ix[a]]-1)*100,2) for c in D['fxr']})
# whole portfolio incl bonds const
bond=sum(p['mv'] for p in D['pos'] if p['type']=='Bond');n0=D['ecY']['nav'][D['ecY']['dates'].index('2026-09-07')];print('bonds',bond,'DD incl bonds approx',round(-17.11*n0/(n0+bond),2))
# round trips FIFO on lots opened >= 2026-06-01
rt=[]
for t,L in trd.items():
    if t not in V:continue
    lots=[]
    f=fxs(t)
    for x in sorted(L,key=lambda z:z['d']):
        if x['a']=='B':lots.append([x['d'],x['q'],x['p']])
        else:
            q=x['q']
            while q>0 and lots:
                l=lots[0];m=min(q,l[1])
                j0,j1=ix[l[0]],ix[x['d']]
                rt.append((t,l[0],x['d'],j1-j0,m*(x['p']*f[j1]-l[2]*f[j0]),(x['p']/l[2]-1)*100,m*l[2]*f[j0],(B['BLEND'].iloc[j1]/B['BLEND'].iloc[j0]-1)*100))
                l[1]-=m;q-=m
                if l[1]<=0:lots.pop(0)
RT=pd.DataFrame(rt,columns='t o c days pl pct n bl'.split());RT['per']=np.where(RT.c>'2026-09-07','post','pre')
def lotpnl(a,b):
    tot=n=0;res=[]
    for t,L in trd.items():
        if t not in V:continue
        f=fxs(t);lots=[]
        # LIFO-free: FIFO incl opening qty
        o={p['ticker']:p for p in bk['positions']}.get(t);
        if o:lots.append(['open',o['qty'],0,0])
        for x in sorted(L,key=lambda z:z['d']):
            j=ix[x['d']]
            if x['a']=='B':
                l=[x['d'],x['q'],x['p']*f[j],0];lots.append(l)
                if a<=x['d']<=b:res.append((t,l,x['q']*x['p']*f[j]))
            else:
                q=x['q']
                for l in lots:
                    m=min(q,l[1]);
                    if m>0:l[3]+=m*(x['p']*f[j]-l[2]);l[1]-=m;q-=m
    return [(t,l[0],round(n),round(l[3]+l[1]*(V[t][-1]-l[2]))) for t,l,n in res]

print('=====')
RT['bucket']=np.where(RT.days<=30,'<=30','>30')
def aft(r,h):
    j=ix[r.c]
    if j+h>=len(dates):return np.nan
    return ((V[r.t][j+h]/V[r.t][j]-1)-(B['BLEND'].iloc[j+h]/B['BLEND'].iloc[j]-1))*100
RT['a20']=RT.apply(lambda r:aft(r,20),axis=1)
print(RT.groupby(['per','bucket']).agg(n=('t','count'),win=('pl',lambda s:(s>0).sum()),pl=('pl','sum'),notional=('n','sum'),med=('pct','median'),a20med=('a20','median'),a20mean=('a20','mean'),na=('a20','count')).round(1))
# mark-to-market 30 sessions after EVERY in-year buy regardless of exit (no selection), vs blend; exclude buys after 2026-10-15 (registered test) and SEEN note
z=[]
for x in T:
    if x['a']=='B' and x['t'] in V and '2026-01-02'<=x['d']<='2026-10-14':
        j=ix[x['d']];n=x['q']*x['p']*fxs(x['t'])[j]
        if j+30<len(dates):z.append((x['d'],x['t'],(x['q']*V[x['t']][j+30]/n-1)*100,(B['BLEND'].iloc[j+30]/B['BLEND'].iloc[j]-1)*100))
z=pd.DataFrame(z,columns=list('dtrb'));z['x']=z.r-z.b;z['h']=np.where(z.d<'2026-07-25','to 24Jul','after')
print(z.groupby('h')[['r','b','x']].agg(['count','median','mean']).round(1));print('all',z[['r','b','x']].agg(['median','mean']).round(1),'share beat',(z.x>0).mean())
# volatility-scaled tickets
for a,b in[('2026-01-02','2026-05-31'),('2026-06-01',last)]:
    L=lotpnl(a,b);R=[]
    for t,d,n,p in L:
        j=ix[d];k=V[t][max(0,j-60):j];k=k[k>0]
        if len(k)>25 and t not in SG:R.append((n,p/n,np.std(np.diff(np.log(k)))*252**.5,t,d))
    R=pd.DataFrame(R,columns='n r v t d'.split());w=(1/R.v);w=w/w.sum()*R.n.sum();print(a,b,len(R),'fixed',round((R.n*R.r).sum()),'volscaled',round((w*R.r).sum()),'vol med',R.v.median(),'corr(v,r)',R[['v','r']].corr(method='spearman').iloc[0,1])
# foreign sleeve excess, by theme
a,b='2026-09-07','2026-12-15';sp=g(B['SPX'],a,b)/100
q=[]
for t in FOR:
    if Q[t][ix[a]]>0 or any(a<x['d']<=b for x in trd.get(t,[])):q.append((themes.get(t),t,pnl(t,a,b),Q[t][ix[a]]*V[t][ix[a]]))
q=pd.DataFrame(q,columns='th t pl w'.split());q['ex']=q.pl-q.w*sp;print(q.sort_values('ex').head(8).round(0),q.ex.sum(),q[q.pl<0].shape,len(q));print('ex 992 share',q.ex[q.t=='992.HK'].sum()/q.ex.sum())
e=D['ecY']
def dn(d):return e['nav'][e['dates'].index(d)]
for d in['2026-09-07','2026-10-14','2026-10-30','2026-11-05','2026-11-06','2026-11-11','2026-11-20','2026-11-25','2026-12-09','2026-12-15']:print(d,'invested %',round(nav[ix[d]]/dn(d)*100,1),'dd',round(dd[d],1))
for d in['2026-10-14','2026-11-05']:print(d,'to trough',round((P['2026-12-15']/P[d]-1)*100,1),'to now',round((P[last]/P[d]-1)*100,1))
R9=RT[RT.c.between('2026-11-05','2026-11-06')];print(R9[['t','a20']])
dj=json.load(open(S+'/pcc/decisions.json',encoding='utf8'))['rows'];f_=[x for x in dj if x['outcome']=='filled'];print(len(dj),len(f_),sum(bool(x.get('logged_after_fill')) for x in f_))
