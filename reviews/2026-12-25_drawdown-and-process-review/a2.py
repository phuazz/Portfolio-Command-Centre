exec(open(__file__.replace('a2.py','base.py'),encoding='utf8').read().replace("print(","(lambda *a,**k:None)("))
last=dates[-1]
# 1 frozen-book counterfactual: hold peak-date quantities, vs actual flows
def frozen(a,b):
    ia,ib=ix[a],ix[b];return sum(Q[t][ia]*(V[t][ib]-V[t][ia]) for t in Q)
for a,b in [('2026-09-07','2026-12-15'),('2026-09-07',last),('2026-09-24',last),('2026-10-14',last),('2026-11-05',last)]:
    act=sum(pnl(t,a,b) for t in Q);f=frozen(a,b);print('window',a,b,'actual',round(act),'frozen',round(f),'trading effect',round(act-f))
# 2 per-fill value added since fill (local px & fx), all fills after 09-07
rows=[]
for x in T:
    if x['d']<='2026-09-07' or x['t'] not in V: 
        if x['d']>'2026-09-07':print('unpriced',x['t'])
        continue
    j=ix[x['d']];f=fxs(x['t']);n=x['q']*x['p']*f[j];now=x['q']*V[x['t']][-1];s=1 if x['a']=='B' else -1
    # position size before
    q0=Q[x['t']][j-1];ddv=dd.get(x['d'],np.nan)
    rows.append(dict(d=x['d'],t=x['t'],a=x['a'],n=n,va=s*(now-n),chg=(now/n-1)*100,dd=ddv,wt=n/nav[j]*100,frac=x['q']/q0*100 if q0 else np.nan,bl=(B['BLEND'].iloc[-1]/B['BLEND'].iloc[j]-1)*100,ref=(x.get('ref')or'')[:70],m=x['d'][:7]))
F=pd.DataFrame(rows)
print(F.drop(columns='m').round(1).to_string())
print(F.groupby(['a','m']).agg(n=('n','count'),notional=('n','sum'),va=('va','sum'),chg=('chg','median')).round(1))
F['b']=pd.cut(F.dd,[-30,-15,-10,-5,1]);print(F.groupby(['a','b'],observed=True).agg(n=('n','count'),notional=('n','sum'),va=('va','sum')).round(0))
# 3 exposure path
cash=np.array(D['ecY']['nav']);cd=pd.Series(cash,D['ecY']['dates'])-pd.Series(nav,dates)
for d in ['2026-09-07','2026-10-14','2026-10-30','2026-11-05','2026-11-20','2026-12-15',last]:
    w=np.array([Q[t][ix[d]]*V[t][ix[d]] for t in Q])/nav[ix[d]];w=np.sort(w[w>0])[::-1]
    print(d,'eq',round(nav[ix[d]]),'recon cash',round(cd[d]),'n',len(w),'top1',round(w[0]*100,1),'top5',round(w[:5].sum()*100,1),'effN',round(1/(w**2).sum(),1),'<0.5%',(w<.005).sum(),'<1%',(w<.01).sum(), 'sum<1%',round(w[w<.01].sum()*100,1))
# 4 realised gains/losses YTD: avg cost with FX of the day; opening invested null -> epoch close
bp={p['ticker']:p for p in bk['positions']};R=[]
for t,L in trd.items():
    if t not in V:continue
    f=fxs(t);o=bp.get(t);q=o['qty'] if o else 0;c=(o['invested'] if o and o.get('invested') is not None else (q*(bk['epochCloses'].get(t) or np.nan) if o else 0))
    opened=dates[0]
    for x in sorted(L,key=lambda z:z['d']):
        if x['a']=='B':q+=x['q'];c+=x['q']*x['p']
        else:
            av=c/q if q else np.nan;R.append((x['d'],t,x['q']*(x['p']-av)*f[ix[x['d']]],(x['p']/av-1)*100));c-=x['q']*av;q-=x['q']
R=pd.DataFrame(R,columns=['d','t','pl','pct']);R['per']=np.where(R.d>'2026-09-07','post','pre')
print(R.groupby('per').apply(lambda g:pd.Series(dict(n=len(g),nan=g.pl.isna().sum(),wins=(g.pl>0).sum(),gain=g.pl[g.pl>0].sum(),loss=g.pl[g.pl<0].sum(),medW=g.pct[g.pct>0].median(),medL=g.pct[g.pct<0].median()))).round(1))
print(R[R.per=='post'].round(1).to_string())
# PGR/PLR on sell dates post adoption
pg=[0,0,0,0]
for per in ['pre','post']:
  rg=rl=ug=ul=0
  for d in sorted(set(R[R.per==per].d)):
    sold=set(R[R.d==d].t)
    for t in V:
        j=ix[d];
        if Q[t][j-1]<=0:continue
        # avg cost to d-1
        o=bp.get(t);q=o['qty'] if o else 0;c=(o['invested'] if o and o.get('invested') is not None else (q*(bk['epochCloses'].get(t) or np.nan) if o else 0))
        for x in sorted(trd.get(t,[]),key=lambda z:z['d']):
            if x['d']>=d:break
            if x['a']=='B':q+=x['q'];c+=x['q']*x['p']
            else:c-=x['q']*c/q;q-=x['q']
        if not q or np.isnan(c) or C[t][j] is None:continue
        g=C[t][j]>c/q
        if t in sold: rg+=g;rl+=not g
        else: ug+=g;ul+=not g
  print(per,'PGR',rg,rg+ug,round(rg/(rg+ug),3),'PLR',rl,rl+ul,round(rl/(rl+ul),3))
# 5 current positions unrealised
P0=pd.DataFrame(D['pos']);P0['w']=P0.mv/P0.mv.sum()*100;P0['un']=(P0.px/P0.avg-1)*100
P0['unS']=P0.mv*(P0.cq/P0.qty)*(1-P0.avg/P0.px)
print(P0.sort_values('mv',ascending=False)[['t','theme','type','acct','ex','mv','w','avg','px','un','unS','ltv']].round(2).to_string())
print('unreal loss',P0.unS[P0.unS<0].sum(),'gain',P0.unS[P0.unS>0].sum(),'n<-20',(P0.un<-20).sum(),(P0[P0.un<-20].unS.sum()),'n<-30',(P0.un<-30).sum(),P0[P0.un<-30].unS.sum())
for k in('rm','rd'):
    m=D[k];print(k,{a:m[a] for a in('periods','from','to','portVol','coveredVol','bB','r2','bS','bX','excl')});r_=pd.DataFrame(m['rows']).sort_values('contrib',ascending=False);print(r_.head(15).round(2).to_string());print(r_.groupby('th')[['w','contrib']].sum().sort_values('contrib',ascending=False).head(12).round(1))
