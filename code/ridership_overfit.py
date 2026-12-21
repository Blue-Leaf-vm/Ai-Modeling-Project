import json
import numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.tree import DecisionTreeClassifier
from project_io import ROOT,save_private
p=ROOT/'data/private/raw/station-ridership-2025.csv';d=pd.read_csv(p,encoding='cp949').dropna(how='all');d=d[d['승하차구분']=='승차'].copy();d['date']=pd.to_datetime(d['수송일자']);d=d[d.date<'2025-11-01'].copy();d['station']=d['호선'].astype(str)+'-'+d['역번호'].astype(int).astype(str);d['count']=d['07-08시간대']+d['08-09시간대'];d=d.sort_values(['station','date']);g=d.groupby('station');d['lag1']=g['count'].shift();d['lag7']=g['count'].shift(7);d['mean7']=g['count'].transform(lambda x:x.shift().rolling(7,min_periods=7).mean());d['lag_date']=g['date'].shift(7);d=d[(d.date-d.lag_date).dt.days==7].dropna(subset=['lag1','lag7','mean7']);d['weekday']=d.date.dt.dayofweek;d['month']=d.date.dt.month
tr=d[d.date<'2025-09-01'].copy();va=d[d.date>='2025-09-01'].copy();threshold=float(tr['count'].quantile(.8));x=['lag1','lag7','mean7','weekday','month']
for s in [tr,va]:s['y']=(s['count']>=threshold).astype(int)
def pk(s,score):
 z=s[['date','station','y']].copy();z['p']=score;z=z.sort_values(['date','p','station'],ascending=[True,False,True]);return float(z.groupby('date').head(10).groupby('date').y.mean().mean())
rows=[]
for depth in [2,4,8,16,None]:
 m=DecisionTreeClassifier(max_depth=depth,min_samples_leaf=1,random_state=42);m.fit(tr[x],tr.y);rows.append({'depth':str(depth),'train':pk(tr,m.predict_proba(tr[x])[:,1]),'valid':pk(va,m.predict_proba(va[x])[:,1])})
save_private(ROOT/'reports/private/ridership-overfit.json',rows)
fig,ax=plt.subplots(figsize=(7,4));ax.plot([r['depth'] for r in rows],[r['train'] for r in rows],marker='o',label='Train');ax.plot([r['depth'] for r in rows],[r['valid'] for r in rows],marker='o',label='Valid');ax.set(xlabel='Decision tree max_depth',ylabel='Daily macro Precision@10',title='Overfitting experiment (Train and Valid)');ax.legend();fig.tight_layout();fig.savefig(ROOT/'reports/private/figures/ridership-overfit.png',dpi=150);print(json.dumps(rows))
