exec(open(__file__.replace('a3.py','base.py'),encoding='utf8').read().replace("print(","(lambda *a,**k:None)("))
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
for n,a,b in W:print(n,'SG',g(sg,a,b),'vs STI',g(B['STI'],a,b),'| foreign',g(fo,a,b),'vs SPX',g(B['SPX'],a,b),'| SG share start',round(sv[a]/(sv[a]+fv[a])*100,1))
for a,b in[('2026-09-07','2026-12-15'),('2026-09-24',last)]:
    print('pnl SG',round(sum(pnl(t,a,b)for t in SG)),'foreign',round(sum(pnl(t,a,b)for t in FOR)))
    ws=sv[a]/(sv[a]+fv[a]);print('Brinson: alloc',round((ws-.5)*(g(B['STI'],a,b)-g(B['SPX'],a,b)),2),'sel SG',round(ws*(g(sg,a,b)-g(B['STI'],a,b)),2),'sel F',round((1-ws)*(g(fo,a,b)-g(B['SPX'],a,b)),2))
    print('fx',{c:round((D['fxr'][c][ix[b]]/D['fxr'][c][ix[a]]-1)*100,2) for c in D['fxr']})
# whole portfolio incl bonds const
bond=sum(p['mv'] for p in D['pos'] if p['type']=='Bond');n0=D['ecY']['nav'][D['ecY']['dates'].index('2026-09-07')];print('bonds',bond,'DD incl bonds approx',round(-17.11*n0/(n0+bond),2))
# trailing beta using weekly up to peak, several offsets
for k in range(5):
    s=P[:'2026-09-07'].iloc[k::5].pct_change().dropna();y=B['BLEND'][:'2026-09-07'].iloc[k::5].pct_change().dropna();c=np.cov(s,y);s2=B['SPX'];print('beta off',k,round(c[0,1]/c[1,1],2),end=' ')
print()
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
print(RT.groupby('per').agg(n=('t','count'),win=('pl',lambda s:(s>0).sum()),pl=('pl','sum'),med=('pct','median'),days=('days','median'),notional=('n','sum'),bl=('bl','median')))
print(RT[RT.per=='post'].round(1).to_string())
sh=RT[(RT.days<=30)];print('<=30 sessions',sh.groupby('per').agg(n=('t','count'),win=('pl',lambda s:(s>0).sum()),pl=('pl','sum'),n_=('n','sum')))
# buys since 8 Sep: total P&L to exit or now
o2=[]
for x in T:
    if x['a']=='B' and x['d']>'2026-08-01':o2.append((x['d'],x['t']))
op=pd.DataFrame([(t,L[0]['d']) for t,L in trd.items()],columns=['t','d'])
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
for a,b in[('2026-06-01','2026-09-07'),('2026-09-08','2026-10-31'),('2026-11-01',last)]:
    z=lotpnl(a,b);print('buys',a,b,'n',len(z),'notional',sum(i[2]for i in z),'P&L to exit/now',sum(i[3]for i in z),'wins',sum(i[3]>0 for i in z))
# Nov 5-6 cluster and other sells relative to blend
def cl(a,b,side='S'):
    k=[x for x in T if a<=x['d']<=b and x['a']==side and x['t'] in V];n=v=bv=0
    for x in k:
        j=ix[x['d']];m=x['q']*x['p']*fxs(x['t'])[j];n+=m;v+=x['q']*V[x['t']][-1];bv+=m*B['BLEND'].iloc[-1]/B['BLEND'].iloc[j]
    print(side,a,b,len(k),'notional',round(n),'now',round(v),'chg%',round((v/n-1)*100,1),'blend%',round((bv/n-1)*100,1))
cl('2026-09-08','2026-10-31');cl('2026-11-05','2026-11-06');cl('2026-12-01','2026-12-09');cl('2026-09-08',last);cl('2026-09-08','2026-10-31','B');cl('2026-11-03','2026-11-05','B');cl('2026-11-18','2026-11-25','B');cl('2026-09-08',last,'B')
# ex NET and 4004
# ES3 path & SG trend
import datetime
h=json.load(open(S+'/pcc/data/history.json'))
for y in('ES3.SI','S27.SI','D05.SI'):
    k=h[y]['history'];s=pd.Series([b['c'] for b in k],[datetime.datetime.fromtimestamp(b['d'],datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d') for b in k]).dropna();ma=s.rolling(200).mean();bel=(s<ma);z=bel['2026-09-01':];print(y,'last',s.iloc[-1],'200d',round(ma.iloc[-1],3),'first below',z[z].index[:3].tolist(),'sessions below since',z.sum(),'50w',round(s.iloc[::5].rolling(50).mean().iloc[-1],2))
    if y=='ES3.SI':
        fb=z[z].index[0];print('ES3 at first below',s[fb],'sold avg',(4000*5.053+4000*5.065+5000*4.982)/13000,'peak',s['2026-08-15':].max())
# SG weight in total incl. bonds/cash; correlation avg
r=pd.DataFrame({t:V[t] for t in Q if Q[t][-1]>0},index=dates)[ '2026-09-07':].iloc[::5].pct_change(fill_method=None).dropna()
w=np.array([Q[t][-1]*V[t][-1] for t in r]);w=w/w.sum();c=r.corr().values;print('avg pair corr post',np.nanmean(c[np.triu_indices(len(c),1)]))
r0=pd.DataFrame({t:V[t] for t in Q if Q[t][ix['2026-09-07']]>0},index=dates)[:'2026-09-07'].iloc[::5].pct_change(fill_method=None).dropna();c=r0.corr().values;print('pre',np.nanmean(c[np.triu_indices(len(c),1)]))
# line vol of ~10k tickets
al=pd.Series({t:np.std(np.diff(np.log(np.where(V[t][-61:]>0,V[t][-61:],np.nan))))*252**.5*100 for t in Q if Q[t][-1]>0});mv=pd.Series({t:Q[t][-1]*V[t][-1] for t in al.index});k=mv.between(8500,14500);print('tickets',k.sum(),'vol range',al[k].min(),al[k].median(),al[k].max(),al[k].idxmin(),al[k].idxmax())
print(al[k].sort_values().round(0).to_dict())
fe=[(x['fee']/(x['q']*x['p'])*1e4,x['ccy']) for x in T if x.get('fee')];fe=pd.DataFrame(fe,columns=['bp','c']);print(fe.groupby('c').bp.agg(['count','median']),'post n',sum(x['d']>'2026-09-07' for x in T))
# refs classification sells post
sr=[x.get('ref','') for x in T if x['a']=='S' and x['d']>'2026-09-07'];print(len(sr),'risk manag',sum('risk manag' in s for s in sr))
