# Trigger on the book's own value, re-entry on the always-invested index within 3% of its peak; book peak reset at re-entry or not
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(__file__.replace('a14.py','a9.py'),encoding='utf8').read().split('def go(')[0])
def run2(r,line=None,reset=True,a=.08,b=.75,re=.03,cost=.002,cr=.015,own_re=False):
    f=(1+r).cumprod().values;S_=SL.reindex(r.index).values;W=[1.];ex=tg=1.;pend=[1.];pk=1.;ip=f[0];ev=[]
    for k in range(1,len(r)):
        W.append(W[-1]*(1+ex*r.iloc[k]+(1-ex)*cr/252));ne=pend.pop(0)
        if ne!=ex:W[-1]*=1-abs(ne-ex)*cost
        ex=ne;pk=max(pk,W[-1]);ip=max(ip,f[k]);d=W[-1]/pk-1
        if tg==1 and d<=-a and not(line and S_[k]<line):tg=b;ev.append(('cut',r.index[k]))
        elif tg<1 and (d>=-re if own_re else f[k]/ip-1>=-re):
            tg=1.;ev.append(('back',r.index[k],round(d*100,1)))
            if reset:pk=W[-1]
        pend.append(tg)
    w=pd.Series(W,r.index);y=(dt.date.fromisoformat(r.index[-1])-dt.date.fromisoformat(r.index[0])).days/365.25
    return round((w.iloc[-1]**(1/y)-1)*100,2),round((w/w.cummax()-1).min()*100,1),sum(e[0]=='cut' for e in ev),ev
r=rb['2010-01-01':].copy();r.iloc[0]=0
for n,k in(('own re-entry',dict(own_re=True,reset=False)),('index re-entry, no reset',dict(reset=False)),('index re-entry, reset',{}),('index re-entry, reset, delay<30',dict(line=30))):
    x=run2(r,**k);print(n,x[:3]);
    if k in({},dict(line=30)):print('  ',x[3])
g=(1+rb).cumprod();print('to yesterday: long-series index dd',round((g.iloc[-1]/g.cummax().iloc[-1]-1)*100,2),'peak',g.idxmax())
D=json.load(open('dump.json'));y=D['bn']['BLEND']['y'];b=1+pd.Series(y['cumReturn'],y['dates'])/100;print('dashboard index dd',round((b.iloc[-1]/b.max()-1)*100,2),'peak',b.idxmax(),b.index[-1],'rise to within 3%',round((.97*b.max()/b.iloc[-1]-1)*100,2))
