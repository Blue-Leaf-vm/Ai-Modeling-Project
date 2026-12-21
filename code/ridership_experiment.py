import json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.ensemble import RandomForestClassifier,HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import precision_score,recall_score,f1_score,roc_auc_score,confusion_matrix
from project_io import ROOT,save_private
if (ROOT/'FINAL_TEST_ALREADY_EVALUATED').exists():
 raise SystemExit('Test was already evaluated. See README before any reproduction.')
lock=ROOT/'reports/private/ridership-final-test.json'
if lock.exists():raise SystemExit('Final Test result already exists; refusing repeat before loading data.')
p=ROOT/'data/private/raw/station-ridership-2025.csv';d=pd.read_csv(p,encoding='cp949').dropna(how='all');d=d[d['승하차구분']=='승차'].copy();d['date']=pd.to_datetime(d['수송일자']);d['station']=d['호선'].astype(str)+'-'+d['역번호'].astype(int).astype(str);d['count']=d['07-08시간대']+d['08-09시간대'];d=d.sort_values(['station','date']);g=d.groupby('station');d['lag1']=g['count'].shift(1);d['lag7']=g['count'].shift(7);d['mean7']=g['count'].transform(lambda x:x.shift(1).rolling(7,min_periods=7).mean());d['lag_date']=g['date'].shift(7);d=d[(d['date']-d['lag_date']).dt.days==7].dropna(subset=['lag1','lag7','mean7']).copy();d['weekday']=d.date.dt.dayofweek.astype(str);d['month']=d.date.dt.month.astype(str)
train=d[d.date<'2025-09-01'].copy();valid=d[(d.date>='2025-09-01')&(d.date<'2025-11-01')].copy();test=d[d.date>='2025-11-01'].copy();threshold=float(train['count'].quantile(.8))
for s in [train,valid,test]:s['y']=(s['count']>=threshold).astype(int)
num=['lag1','lag7','mean7'];cat=['station','weekday','month'];feat=num+cat
models={'logistic':make_pipeline(ColumnTransformer([('n',StandardScaler(),num),('c',OneHotEncoder(handle_unknown='ignore'),cat)]),LogisticRegression(max_iter=1500,random_state=42)), 'forest':RandomForestClassifier(n_estimators=100,max_depth=12,min_samples_leaf=15,n_jobs=-1,random_state=42), 'boost':HistGradientBoostingClassifier(max_iter=120,max_leaf_nodes=15,random_state=42)}
# Tree models use numeric lag and calendar features; train-only fit.
def xy(s):
 x=s[num].copy();x['weekday']=s.date.dt.dayofweek;x['month']=s.date.dt.month;return x

def metrics(s,score):
 y=s.y.to_numpy();score=np.asarray(score);pred=score>=.5; z=s[['date','station','y']].copy();z['score']=score;z=z.sort_values(['date','score','station'],ascending=[True,False,True]);top=z.groupby('date').head(10);daily=top.groupby('date').y.mean();prev=s.groupby('date').y.mean();eligible=prev[prev>0];return {'n':len(s),'positive':int(y.sum()),'precision':precision_score(y,pred,zero_division=0),'recall':recall_score(y,pred,zero_division=0),'f1':f1_score(y,pred,zero_division=0),'auc':roc_auc_score(y,score),'confusion':confusion_matrix(y,pred,labels=[0,1]).tolist(),'precision_at_10':daily.mean(),'random_precision':prev.mean(),'daily_lift':(daily.loc[eligible.index]/eligible).mean(),'top10_hits_total':int(top.y.sum()),'days':int(len(daily))}
res={};fitted={}
for name,m in models.items():
 x=train[feat] if name=='logistic' else xy(train);vx=valid[feat] if name=='logistic' else xy(valid);m.fit(x,train.y);fitted[name]=m;res[name]={'train':metrics(train,m.predict_proba(x)[:,1]),'valid':metrics(valid,m.predict_proba(vx)[:,1])}
for name in ['none','human_week_ago']:
 res[name]={}
 for split,s in [('train',train),('valid',valid)]:
  score=np.zeros(len(s)) if name=='none' else (s.lag7>=threshold).astype(float);res[name][split]=metrics(s,score)
chosen=max(models,key=lambda x:res[x]['valid']['precision_at_10']);print('chosen',chosen,'valid', {k:round(v['valid']['precision_at_10'],4) for k,v in res.items()},flush=True)
# Lock selection before accessing Test labels for scoring, and prevent a second evaluation.
lock=ROOT/'reports/private/ridership-final-test.json'
if lock.exists():raise SystemExit('Final Test result already exists; refusing repeat.')
model=fitted[chosen];tx=test[feat] if chosen=='logistic' else xy(test);scores=model.predict_proba(tx)[:,1];result=metrics(test,scores)
# Retain the exact scored records and deterministic ranking for independent audit.
audit=test[['date','station','count','y']].copy();audit['score']=scores
audit=audit.sort_values(['date','score','station'],ascending=[True,False,True]);audit['rank']=audit.groupby('date').cumcount()+1
audit.to_csv(ROOT/'reports/private/ridership-test-scores.csv',index=False)
audit[audit['rank']<=10].to_csv(ROOT/'reports/private/ridership-test-top10.csv',index=False)
resultdoc={'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'assumption':'lagged counts available at prediction time; release latency unverified','target':'07-09 boarding >= training 80th percentile','threshold':threshold,'train_dates':['2025-01-08','2025-08-31'],'valid_dates':['2025-09-01','2025-10-31'],'test_dates':['2025-11-01','2025-12-31'],'k':10,'models':res,'selected':chosen,'selection':'maximum validation macro daily Precision@10; tie insertion order','test':result,'test_evaluations':1}
fd=__import__('os').open(lock,__import__('os').O_WRONLY|__import__('os').O_CREAT|__import__('os').O_EXCL,0o600)
with __import__('os').fdopen(fd,'w') as f:json.dump(resultdoc,f,ensure_ascii=False,indent=2)
errors=test[['date','station','count','y']].copy();errors['probability']=scores;errors['prediction']=(scores>=.5).astype(int);errors[errors.y!=errors.prediction].head(30).to_csv(ROOT/'reports/private/ridership-test-errors.csv',index=False)
print(json.dumps({'threshold':threshold,'selected':chosen,'test':result},ensure_ascii=False,indent=2))
