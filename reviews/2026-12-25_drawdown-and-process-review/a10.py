# Why beta to the 50/50 rose from 1.00 (7 Sep) to 1.36 (26 Oct): names, holdings changes and window effects
src=open(__file__.replace('a10.py','a5.py'),encoding='utf8').read().split('# A entry state')[0]
exec(src.replace("print(","(lambda *a,**k:None)(").replace("'a5.py'","'a10.py'"))
bl=B['BLEND'];mk=np.log(bl).diff();N_=np.array(D['nav'],float)
val={t:np.array(Q[t],float)*V[t] for t in Q}
flow={t:np.zeros(len(dates)) for t in Q}
for x in T:
    if x['t'] in flow and x['d'] in ix:flow[x['t']][ix[x['d']]]+=(1 if x['a']=='B' else -1)*x['q']*x['p']*fxs(x['t'])[ix[x['d']]]
eqv=sum(val.values());cash=0.;c_=[];dep=[]
for i in range(len(dates)):
    cash-=sum(flow[t][i] for t in Q) if i else 0
    if cash<0:cash=0.
    c_.append(cash)
nav=eqv+np.array(c_)
con=pd.DataFrame({t:np.r_[0,(val[t][1:]-val[t][:-1]-flow[t][1:])/nav[:-1]] for t in Q},index=dates)
book=con.sum(axis=1);print('book check: rebuilt vs engine daily corr',np.corrcoef(book[1:],np.log(P).diff()[1:])[0,1].round(4),'invested',{d:round(eqv[ix[d]]/nav[ix[d]],3) for d in('2026-06-15','2026-07-31','2026-09-07','2026-10-26','2026-12-24')})
def bt(s,e,n=60,m=mk):
    i=ix[e];x=s.rolling(3).sum().iloc[i-n+1:i+1];y=m.rolling(3).sum().iloc[i-n+1:i+1];return np.cov(x,y)[0,1]/y.var(),x.corr(y),y.std(),x.std()
a,b='2026-09-07','2026-10-26'
for d in(a,b,'2026-12-24'):print(d,'beta',[round(v,4) for v in bt(book,d)],'window from',dates[ix[d]-59])
cb=lambda d:pd.Series({t:bt(con[t],d)[0] for t in Q})
A_,B_=cb(a),cb(b);dl=(B_-A_).sort_values();print('sum',A_.sum().round(3),B_.sum().round(3))
print('by sleeve',{n:(round(A_[l].sum(),2),round(B_[l].sum(),2)) for n,l in(('ES3',['ES3']),('Singapore ex ES3',[t for t in SG if t!='ES3' and t in Q]),('Overseas',[t for t in FOR if t in Q]))})
th=pd.Series({t:(themes.get(t) if t not in SG else 'Singapore: '+('ES3' if t=='ES3' else 'other')) for t in Q})
g=pd.DataFrame({'sep':A_.groupby(th).sum(),'oct':B_.groupby(th).sum()});g['d']=g.oct-g.sep;print(g.sort_values('d').round(3).iloc[[*range(5),*range(-14,0)]].to_string())
print('names up',dl.iloc[-14:].round(3).to_dict());print('names down',dl.iloc[:8].round(3).to_dict())
# frozen holdings: 7 Sep and 1 Jul quantities, constant quantity, same cash at that date
def frozen(d0,e):
    q={t:Q[t][ix[d0]] for t in Q};v=sum(q[t]*V[t] for t in Q)+c_[ix[d0]];return bt(pd.Series(np.r_[0,v[1:]/v[:-1]-1],dates),e)[0]
print('frozen 7 Sep holdings: beta in window to 7 Sep',round(frozen(a,a),2),'to 26 Oct',round(frozen(a,b),2));print('26 Oct holdings: window to 7 Sep',round(frozen(b,a),2),'to 26 Oct',round(frozen(b,b),2));print('24 Dec holdings: to 26 Oct',round(frozen('2026-12-24',b),2),'to 24 Dec',round(frozen('2026-12-24','2026-12-24'),2))
# legs
for n in('STI','SPX'):
    mm=np.log(B[n]).diff();print(n,'vol of 3-session move',{d:(bt(book,d,m=mm)[2]*100).round(2) for d in(a,b,'2026-12-24')},'beta',{d:round(bt(book,d,m=mm)[0],2) for d in(a,b,'2026-12-24')},'corr',{d:round(bt(book,d,m=mm)[1],2) for d in(a,b,'2026-12-24')})
i=pd.Series(1,index=dates)
def two(e):
    k=ix[e];Y=book.rolling(3).sum().iloc[k-59:k+1];X=np.column_stack([np.ones(60),*[np.log(B[n]).diff().rolling(3).sum().iloc[k-59:k+1] for n in('STI','SPX')]]);return np.linalg.lstsq(X,Y,rcond=None)[0][1:].round(2)
print('joint betas STI,SPX',{d:two(d) for d in(a,b,'2026-12-24')},'STI-SPX corr',{d:round(np.log(B['STI']).diff().rolling(3).sum().iloc[ix[d]-59:ix[d]+1].corr(np.log(B['SPX']).diff().rolling(3).sum().iloc[ix[d]-59:ix[d]+1]),2) for d in(a,b,'2026-12-24')})
f=[x for x in T if a<x['d']<=b];print('fills 8 Sep-26 Oct');[print(x['d'],x['a'],x['t'],round(x['q']*x['p']*fxs(x['t'])[ix[x['d']]]) if x['t'] in Q else '') for x in f]
rng=np.random.default_rng(3);k=ix[b];X=pd.DataFrame({'b':book.rolling(3).sum(),'m':mk.rolling(3).sum()}).iloc[k-59:k+1].values;s=[]
for _ in range(2000):
    st=rng.integers(0,51,6);z=np.vstack([X[j:j+10] for j in st]);s.append(np.cov(z.T)[0,1]/z[:,1].var(ddof=1))
print('26 Oct beta 90% block-bootstrap range',np.quantile(s,[.05,.95]).round(2))
