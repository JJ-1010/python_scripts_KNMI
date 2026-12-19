import os
from zipfile import ZipFile
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

#see https://many-other-things.blogspot.com/2026/11/a-quick-post-about-seasons.html

#parse zips from knmi download
#not robust method

folder=os.getcwd()

dfs=[]
files=[]
skiprows=30
for file in os.listdir(folder):
    if(file.endswith('.zip')):
        with ZipFile(folder+'/'+file, 'r') as myzip:
            with myzip.open(myzip.infolist()[0].filename) as myfile:
                df=pd.read_csv(myfile,sep=',',skiprows=skiprows)
        
        df.columns=[d.strip() for d in df.columns]
        for col in df.columns:
            if(df[col].dtype=='object'):
                df[col]=df[col].str.strip()
                df.loc[df[col]=='',col]='-9999'
                df[col]=df[col].astype(int)
        dfs+=[df]
        files+=[file]
    else:
        continue
        
#avg the data
df=pd.concat(dfs)
df[df==-9999]=np.nan
df['MMDD']=df.YYYYMMDD.astype(str).str[4:]
df=df.groupby('MMDD').mean().reset_index()
df=df.drop(59) #schrikkeldag
MMDD=df.MMDD

#fit the data
#temp - T
#sun - Q
temp='T'
sun='Q'
ylim=215

dff=pd.concat([df,df,df]).reset_index().rolling(91,center=True).mean().iloc[365:365*2]
df['T_roll']=dff[temp].values
df['Q_roll']=dff[sun].values
df.MMDD=MMDD

#%% plot 1
fig, ax = plt.subplots(figsize=[10,7])

x_data=pd.date_range('2021-01-01', periods=365, freq='D')
ax.plot(x_data,df[temp],label='Avg Temperature',color='b')
ax.plot(x_data,df[sun],label='Avg Irradiance',color='orange')
ax.plot(x_data,df['T_roll'],color='aqua',label='Temperature & Rolling Window')
ax.plot(x_data,df['Q_roll'],color='yellow',label='Irradiance & Rolling Window')
ax.grid()
ax.set_ylim([0,ylim])
ax.legend()
ax.xaxis.set_major_locator(mdates.MonthLocator())
# get only the month to show in the x-axis:
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
ax.set_title('data from 2021 to 2024, including')

#%% plot 2
seasonstarts=[MMDD[MMDD=='0320'].index[0],MMDD[MMDD=='0621'].index[0],MMDD[MMDD=='0921'].index[0],MMDD[MMDD=='1221'].index[0]]
rollingseasonstarts=[df[df.Q_roll>=np.percentile(df.Q_roll,25)].index[0],df[df.Q_roll>=np.percentile(df.Q_roll,75)].index[0],df[df.Q_roll>=np.percentile(df.Q_roll,75)].index[-1],df[df.Q_roll>=np.percentile(df.Q_roll,25)].index[-1]]
seasons=['Spring','Summer','Autumn','Winter']

fig, ax = plt.subplots(figsize=[10,7])
x_data=pd.date_range('2021-01-01', periods=365, freq='D')
ax.plot(x_data,df[temp],label='Avg Temperature',color='b')
ax.plot(x_data,df[sun],label='Avg Irradiance',color='orange')
ax.plot(x_data,df['T_roll'],color='aqua',label='Temperature & Rolling Window')
ax.plot(x_data,df['Q_roll'],color='yellow',label='Irradiance & Rolling Window')
ax.grid()
for i,s in enumerate(seasonstarts):
    if(i==0):
        ax.vlines(x_data[seasonstarts],ymin=0,ymax=ylim,color='r',label='Season start')
        ax.vlines(x_data[rollingseasonstarts],ymin=0,ymax=ylim,color='violet',label='Irradiance Season start')
    else:
        ax.vlines(x_data[seasonstarts],ymin=0,ymax=ylim,color='r')
        ax.vlines(x_data[rollingseasonstarts],ymin=0,ymax=ylim,color='violet')
    ax.text(x_data[seasonstarts][i],0,seasons[i])
ax.legend()
ax.xaxis.set_major_locator(mdates.MonthLocator())
ax.set_ylim([0,ylim])
# Get only the month to show in the x-axis:
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b'))
ax.set_title('data from 2021 to 2024, including')
