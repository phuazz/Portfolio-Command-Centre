# Sentiment delay on the single-step ladder. Lines are the sentiment page's own (30 and 41.5); none fitted.
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ladder import *
s=open('C:/dev/crowd-sentiment/index.html',encoding='utf8').read();i=s.index('const INLINE = ')+15
Q=json.JSONDecoder().raw_decode(s[i:])[0]['series'];sen=pd.Series(Q['average21'],Q['dates'],dtype=float).dropna()
al=sorted(set(sen.index)|set(rb.index));SL=sen.reindex(al).ffill().shift(1).reindex(rb.index)  # reading known the session before the signal close
def go(r,line=None,a=.08,b=.75,re=.03,cost=.002,cr=.015):
    ref=(1+r).cumprod().values;S_=SL.reindex(r.index).values;W=[1.];ex=tg=1.;pend=[1.];pk=ref[0];ev=[];blk=None
    for k in range(1,len(r)):
        W.append(W[-1]*(1+ex*r.iloc[k]+(1-ex)*cr/252));ne=pend.pop(0)
        if ne!=ex:W[-1]*=1-abs(ne-ex)*cost
        ex=ne;pk=max(pk,ref[k]);d=ref[k]/pk-1
        if tg==1 and d<=-a:
            if line is None or not S_[k]<line:tg=b;ev.append((r.index[k],'cut',round(d*100,1),round(S_[k],1)));blk=None
            elif blk is None:blk=1;ev.append((r.index[k],'blocked',round(d*100,1),round(S_[k],1)))
        elif d>=-re:
            if tg<1:tg=1.;ev.append((r.index[k],'re-enter',round(d*100,1),''))
            blk=None
        pend.append(tg)
    w=pd.Series(W,r.index);y=(dt.date.fromisoformat(r.index[-1])-dt.date.fromisoformat(r.index[0])).days/365.25
    return w,round((w.iloc[-1]**(1/y)-1)*100,2),round((w/w.cummax()-1).min()*100,1),ev
for st0 in('2008-01-02','2010-01-01'):
    r=rb[st0:].copy();r.iloc[0]=0;print('==',st0,'hold',go(r,a=9)[1:3])
    for l in(None,30,41.5):
        w,c,m,ev=go(r,l);print('line',l,'CAGR',c,'maxDD',m,'cuts',sum(e[1]=='cut' for e in ev),'delays',sum(e[1]=='blocked' for e in ev))
        if st0<'2010' or l is None:
            if st0<'2010':print('  ',ev)
        print('   by spell',[(a,round((w[a:b].iloc[-1]/w[a:b].iloc[0]-1)*100,1)) for a,b in(('2008-01-02','2009-12-31'),('2011-07-01','2012-06-30'),('2015-06-01','2016-12-31'),('2018-01-20','2019-06-30'),('2020-01-15','2020-12-31'),('2022-01-01','2022-12-31'),('2025-02-01','2025-08-31'),('2026-08-15','2026-12-24')) if a>=st0])
for l,h in((0,30),(30,41.5),(41.5,101)):
    f=(rb+1).cumprod();fw=(f.shift(-22)/f.shift(-1)-1)*100;dd=f/f.cummax()-1;m=(SL>=l)&(SL<h);k=m&(dd<=-.08);print('21d fwd 50/50, sentiment',l,h,'all',round(fw[m].mean(),2),round((fw[m]>0).mean()*100),int(m.sum()),'| when >=8% down',round(fw[k].mean(),2),round((fw[k]>0).mean()*100),int(k.sum()),'2008',round(fw[k&(fw.index<'2010')].mean(),2))
print('sentiment on own-book dates',{d:round(sen[:d].iloc[-1],1) for d in('2026-10-14','2026-10-22','2026-11-05','2026-11-06','2026-11-18','2026-11-20','2026-12-01','2026-12-09','2026-12-15','2026-12-24')},'min since Sep',sen['2026-09-01':].min(),sen['2026-09-01':].idxmin())
# Owner's question: no time limit, and a line at 20. Spells below each line, with the index move until the reading recovers.
f=(rb+1).cumprod();dd=f/f.cummax()-1
for l in(30,20):
    m=(SL<l);w,c,mx,ev=go(rb['2010-01-01':].pipe(lambda z:z.where(z.index!=z.index[0],0)),l);print('line',l,'from 2010',c,mx,'delays',[e for e in ev if e[1]=='blocked'])
    k=m&(dd<=-.08);fw=(f.shift(-22)/f.shift(-1)-1)*100;print('  days below',int(m.sum()),'and >=8% down',int(k.sum()),'next 21d mean',round(fw[k].mean(),2),'up %',round((fw[k].dropna()>0).mean()*100),'2008-09 mean',round(fw[k&(fw.index<'2010')].mean(),2),'n',int((k&(fw.index<'2010')).sum()),'after 2010 mean',round(fw[k&(fw.index>='2010')].mean(),2),'up %',round((fw[k&(fw.index>='2010')].dropna()>0).mean()*100))
    sp=[];st=None
    for i in range(len(f)):
        if k.iloc[i] and st is None:st=i
        if st is not None and (not m.iloc[i] or i==len(f)-1):
            x=f.iloc[st:i+1]/f.iloc[st]-1;sp.append((f.index[st],i-st,round(x.min()*100,1),round(x.iloc[-1]*100,1)));st=None
    print('  spells (start, sessions, worst, at end)',sp)
