import pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from project_io import ROOT
p=ROOT/'data/private/raw/station-ridership-2025.csv';d=pd.read_csv(p,encoding='cp949').dropna(how='all');d=d[d['승하차구분']=='승차'].copy();d['date']=pd.to_datetime(d['수송일자']);d=d[d.date<'2025-09-01'];d['count']=d['07-08시간대']+d['08-09시간대'];out=ROOT/'reports/private/figures'
fig,ax=plt.subplots(figsize=(7,4));ax.hist(d['count'],bins=50,color='#2563eb');ax.axvline(3890,color='red',label='Train threshold 3890');ax.set(xlabel='07–09 boardings per station-line',ylabel='Train rows',title='Train morning boarding distribution');ax.legend();fig.tight_layout();fig.savefig(out/'ridership-distribution.png',dpi=150)
fig,ax=plt.subplots(figsize=(7,4));daily=d.groupby('date')['count'].sum().groupby(lambda x:x.dayofweek).mean();ax.bar(['Mon','Tue','Wed','Thu','Fri','Sat','Sun'],daily.values,color='#2563eb');ax.set(ylabel='Mean total boardings',title='Train morning boardings by weekday');fig.tight_layout();fig.savefig(out/'ridership-weekday.png',dpi=150)
