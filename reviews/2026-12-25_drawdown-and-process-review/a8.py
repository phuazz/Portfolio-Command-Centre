import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ladder import *
    from ladder import run as R0
i=(1+rb).cumprod()['2010-01-01':];dd=i/i.cummax()-1
# first close at or below -14.6% in each episode; then hold vs cut to 75% until within 3% of the peak, next-close
k=0;inn=False;n=len(i)
print('cut-late test: first day <= -14.6% in each episode since 2010, plus 2008 separately')
for nm,s in(('2008-26',(1+rb).cumprod()),):
    d0=s/s.cummax()-1;r=s.pct_change().fillna(0).values;inn=False
    for a in range(len(s)):
        if not inn and d0.iloc[a]<=-.146:
            inn=True;pk=s.iloc[:a+1].max();h=c=1.;hm=cm=0.;hp=cp=1.;ex=1.;out=None;st_=a
            for j in range(a+1,min(a+253,len(s))):
                e=.75 if j>a+1 and (out is None or j<=out+1) else 1.
                h*=1+r[j];c*=1+e*r[j]+(1-e)*.015/252
                hp=max(hp,h);cp=max(cp,c);hm=min(hm,h-1);cm=min(cm,c-1)
                if out is None and s.iloc[j]/pk-1>=-.03:out=j
            print(s.index[a],'12m hold',round((h-1)*100,1),'cut',round((c-.001-1)*100,1),'| further low hold',round(hm*100,1),'cut',round(cm*100,1),'| re-entry',s.index[out] if out else 'none in 12m','sessions',j-a)
        if inn and d0.iloc[a]>-1e-9:inn=False
# rule on own drawdown (book measured on its own value) v always-invested reference
def own(a=.08,b=.75,re=.03,r=None,cost=.002,cr=.015,A=252):
    W=[1.];ex=tg=1.;pend=[1.];pk=1.;t=0
    for v in r[1:]:
        W.append(W[-1]*(1+ex*v+(1-ex)*cr/A));ne=pend.pop(0)
        if ne!=ex:W[-1]*=1-abs(ne-ex)*cost;t+=1
        ex=ne;pk=max(pk,W[-1]);d=W[-1]/pk-1
        if tg==1 and d<=-a:tg=b
        elif tg<1 and d>=-re:tg=1.
        pend.append(tg)
    w=pd.Series(W);y=len(r)/252;return round((w.iloc[-1]**(1/y)-1)*100,2),round((w/w.cummax()-1).min()*100,1),t
r2=rb['2010-01-01':].copy();r2.iloc[0]=0
print('own-value peak from 2010',own(r=r2.values),'two years-ish; -8:75')
import json
D=json.load(open(S+'/dump.json'))
print('nav',round(D['nav'][-1]),'pos by type',pd.DataFrame(D['pos']).groupby('type').mv.sum().round(0).to_dict())
