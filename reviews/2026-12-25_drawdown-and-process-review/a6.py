src=open(__file__.replace('a6.py','a5.py'),encoding='utf8').read().split('# A entry state')[0]
exec(src.replace("print(","(lambda *a,**k:None)(").replace("'a5.py'","'a6.py'"))
FX_=[t for t in FOR if t!='MRNA.US'];fx_,_=sleeve(FX_)
w=lambda s:pd.Series(s.values[-130:]).iloc[::5].pct_change().dropna()
a,b,c,d=w(sg),w(fo),w(fx_),w(B['SPX']);vol=lambda s:round(s.std()*52**.5*100,1);co=lambda x,y:round(np.corrcoef(x,y)[0,1],2)
print('vol SG,overseas,exMRNA,SPX',vol(a),vol(b),vol(c),vol(d),'corr SG vs',co(a,b),co(a,c),co(a,d));print('50/50 SG+overseas',vol((a+b)/2),'exMRNA',vol((a+c)/2),'SG+SPX',vol((a+d)/2))
