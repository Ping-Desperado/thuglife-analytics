from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
st.set_page_config(page_title='THUGLIFE Analytics',layout='wide')
M=['Kill','Assist','Player Damage','Building Damage','Heal','Endure','Deaths','Revive','Monster','Flag Repair','Boss Kill','Boss Damage']
O=['Salt888','Myst','TMZGuild #1','Onyx','TMZGuild #2','MoonShade']
GOLD='#D6B574'; BLUE='#6CA9D5'; COLORS=[GOLD,BLUE,'#81B9A1','#A997D4','#D58C83','#9BA8BB','#C2A17E','#72C6CF','#D3A5C5','#B4C47B']
st.markdown('''<style>.block-container{max-width:1500px;padding-top:2rem;padding-bottom:3rem} [data-testid="stMetric"]{background:#172333;border:1px solid #283648;border-radius:12px;padding:18px} [data-testid="stMetricValue"]{color:#D6B574;font-size:1.8rem} [data-testid="stSidebar"]{border-right:1px solid #283648} h1,h2,h3{letter-spacing:-.025em} </style>''',unsafe_allow_html=True)
@st.cache_data
def load():
 d=pd.read_csv(Path(__file__).parent/'data/master_dataset.csv'); assert len(d)==1712 and d.Dataset.nunique()==12
 d['Active']=d[M].ne(0).any(axis=1); d[M]=d[M].where(d[M]>=0); d['Match label']=d.Match.map(dict(enumerate(O,1))); return d
D=load(); T=D[D.Guild.eq('ThugLife')];
def chart(f,h=360):
 f.update_layout(template='plotly_dark',paper_bgcolor='#172333',plot_bgcolor='#172333',font=dict(color='#DCE4EF',size=12),height=h,margin=dict(l=20,r=35,t=25,b=35),legend=dict(orientation='h',y=-.22),colorway=COLORS); f.update_xaxes(gridcolor='#29384A',zeroline=False); f.update_yaxes(gridcolor='#29384A',zeroline=False); st.plotly_chart(f,use_container_width=True,theme=None)
def rank(x,m,mode='Average'):
 g=x[x.Active].groupby(['Player','Job']); a=g[m].mean() if mode=='Average' else g[m].sum(min_count=1); return pd.concat([a,g.size().rename('Appearances')],axis=1).reset_index().dropna(subset=[m]).sort_values([m,'Player'],ascending=[m=='Deaths',True]).reset_index(drop=True)
def bars(a,m,n=10):
 a=a.head(n).copy(); labels=[f'{i+1:02d}  {p} · {j}' for i,(p,j) in enumerate(zip(a.Player,a.Job))]; f=go.Figure(go.Bar(x=a[m],y=labels,orientation='h',marker_color=[GOLD if i<3 else BLUE for i in range(len(a))],text=[f'{v:,.1f}'.rstrip('0').rstrip('.') if v%1 else f'{v:,.0f}' for v in a[m]],textposition='auto',hovertemplate='%{y}<br>%{x:,.2f}<extra></extra>')); f.update_yaxes(autorange='reversed',categoryorder='array',categoryarray=labels); f.update_xaxes(rangemode='tozero'); chart(f,max(340,32*len(a)+75))
def trend(x,m):
 a=x.groupby(['Match','Match label','Field'])[m].sum(min_count=1).reset_index().sort_values('Match'); f=px.line(a,x='Match label',y=m,color='Field',markers=True,color_discrete_map={'Main':GOLD,'Secondary':BLUE},category_orders={'Match label':O}); f.update_traces(line_width=3,marker_size=8,connectgaps=False); f.update_layout(xaxis_title=None,yaxis_title=m); chart(f)
def cards(items):
 for c,(k,v) in zip(st.columns(len(items)),items): c.metric(k,v)
st.title('THUGLIFE')
st.caption('Guild League Statistics')
page=st.radio('Navigation',['Player Statistics','Ranking','Comparison','Match History','Overview'],horizontal=True,label_visibility='collapsed')
field=st.radio('Battlefield',['Main','Secondary','All'],horizontal=True)
with st.expander('Filter matches (optional)'):
 matches=st.multiselect('Matches',list(range(1,7)),default=list(range(1,7)),format_func=lambda i:O[i-1])
X=T[T.Match.isin(matches)]; X=X if field=='All' else X[X.Field.eq(field)]; A=X[X.Active]; st.header(page)
if X.empty or A.empty: st.info('No active records for this selection.'); st.stop()
if page=='Overview':
 cards([('Matches',X.Match.nunique()),('Characters',A.Player.nunique()),('Kills',f'{A.Kill.sum():,.0f}'),('Revives',f'{A.Revive.sum():,.0f}')]); l,r=st.columns([1,1.35]);
 with l:
  st.subheader('Class distribution'); q=A.groupby('Job').size().reset_index(name='Appearances'); f=px.pie(q,names='Job',values='Appearances',hole=.72,color_discrete_sequence=COLORS); f.update_traces(textinfo='percent'); f.update_layout(annotations=[dict(text=f'{len(A):,}<br>records',x=.5,y=.5,showarrow=False,font_size=16)],legend=dict(orientation='v',x=1,y=.5)); chart(f)
 with r:
  st.subheader('Top players'); m=st.selectbox('Metric',M,key='overview_metric'); bars(rank(A,m),m)
 st.subheader('Guild performance by match'); m=st.selectbox('Trend metric',M,key='trend_metric'); trend(A,m); st.caption('Class distribution counts active battlefield appearances, not unique people. Trend uses totals per battlefield.')
elif page=='Ranking':
 l,r,s=st.columns(3); j=l.selectbox('Class',['All']+sorted(A.Job.unique())); m=r.selectbox('Metric',M); mode=s.selectbox('Aggregation',['Average','Total']); q=rank(A if j=='All' else A[A.Job.eq(j)],m,mode); st.subheader(f'Top 15 · {m}'); bars(q,m,15); q.index+=1; st.dataframe(q,use_container_width=True); st.caption('Average per active battlefield appearance. Deaths: lower is ranked first. No combined role score.')
elif page=='Player Statistics':
 p=st.selectbox('Character',sorted(X.Player.unique())); y=X[X.Player.eq(p)]; a=y[y.Active]; st.subheader(p); st.caption(' / '.join(y.Job.unique())); cards([('Active appearances',len(a)),('Kills',f'{a.Kill.sum():,.0f}'),('Assists',f'{a.Assist.sum():,.0f}'),('Deaths',f'{a.Deaths.sum():,.0f}')]); m=st.selectbox('Performance metric',M); trend(a,m); st.subheader('All metrics'); st.dataframe(pd.DataFrame({'Total':a[M].sum(min_count=1),'Average / appearance':a[M].mean()}),use_container_width=True); st.subheader('Match records'); st.dataframe(y[['Match label','Field','Job','Active']+M],hide_index=True,use_container_width=True)
elif page=='Comparison':
 pool=D[D.Match.isin(matches) & D.Active]; pool=pool if field=='All' else pool[pool.Field.eq(field)]
 guilds=st.multiselect('Guild (optional)',sorted(pool.Guild.unique()),default=['ThugLife']); pool=pool[pool.Guild.isin(guilds)]
 jobs=st.multiselect('Class (optional)',sorted(pool.Job.unique())); pool=pool[pool.Job.isin(jobs)] if jobs else pool
 pool=pool.copy(); pool['Character']=pool.Player+' · '+pool.Job+' · '+pool.Guild
 options=sorted(pool.Character.unique()); selected=st.multiselect('Search and select players — any class',options,max_selections=8)
 if not selected: st.info('Select two or more characters to compare.'); st.stop()
 a=pool[pool.Character.isin(selected)]; mode=st.radio('Values',['Average','Total'],horizontal=True); g=a.groupby('Character'); q=g[M].mean() if mode=='Average' else g[M].sum(min_count=1); q=q.reindex(selected)
 m=st.selectbox('Statistic',M); b=q[m].dropna().sort_values(ascending=m=='Deaths'); f=go.Figure(go.Bar(x=b.values,y=b.index,orientation='h',marker_color=[COLORS[selected.index(n)%len(COLORS)] for n in b.index],text=[f'{v:,.1f}' for v in b.values],textposition='auto')); f.update_yaxes(autorange='reversed',categoryorder='array',categoryarray=b.index.tolist()); chart(f,max(300,45*len(b)+90))
 st.subheader('Player Power Comparison')
 power_mode=st.radio('Power benchmark',['Overall Power','Class Power'],horizontal=True)
 axes=st.multiselect('Power attributes',M,default=M[:8],key='power_axes')
 reference=D[D.Match.isin(matches) & D.Active].copy()
 if field!='All': reference=reference[reference.Field.eq(field)]
 reference['Character']=reference.Player+' · '+reference.Job+' · '+reference.Guild
 rg=reference.groupby(['Character','Job'])[M]
 ref=rg.mean() if mode=='Average' else rg.sum(min_count=1)
 ref=ref.reset_index()
 if len(axes)<3: st.info('Select at least three power attributes.')
 else:
  radar=go.Figure()
  labels=['Survival (low deaths)' if k=='Deaths' else k for k in axes]
  for i,n in enumerate(selected):
   job=a.loc[a.Character.eq(n),'Job'].iloc[0]
   base=ref if power_mode=='Overall Power' else ref[ref.Job.eq(job)]
   scores=[]; raw=[]
   for k in axes:
    v=q.loc[n,k]; vals=base[k].dropna(); raw.append(v)
    if pd.isna(v) or vals.empty: score=None
    elif k=='Deaths': score=100*((vals>v).sum()+.5*(vals==v).sum())/len(vals)
    elif v==0: score=0
    else: score=100*((vals<v).sum()+.5*(vals==v).sum())/len(vals)
    scores.append(score)
   radar.add_trace(go.Scatterpolar(r=scores+scores[:1],theta=labels+labels[:1],customdata=raw+raw[:1],name=n,fill='toself',opacity=.8,line=dict(color=COLORS[i%len(COLORS)],width=2),hovertemplate='%{theta}<br>Power: %{r:.1f}/100<br>Actual: %{customdata:,.2f}<extra>%{fullData.name}</extra>',connectgaps=False))
  radar.update_layout(polar=dict(bgcolor='#172333',radialaxis=dict(range=[0,100],tickvals=[20,40,60,80,100],gridcolor='#39485A'),angularaxis=dict(gridcolor='#39485A')),showlegend=True)
  chart(radar,540)
  st.caption('Power is a relative percentile (0–100), not in-game combat power. Benchmark: all active characters in the selected fields and matches, or each character’s own class. Zero positive metrics score zero; deaths are reversed. Missing values are excluded. Class Power measures relative class standing, not absolute cross-class strength.')
 st.subheader('All statistics'); st.dataframe(q.T.style.format('{:,.2f}',na_rep='—'),use_container_width=True); st.caption('Average per active battlefield appearance; total sums selected appearances. Cross-class values are not an overall skill score.')
 st.subheader('Match history'); h=a.groupby(['Match','Match label','Character'])[m].agg('mean' if mode=='Average' else lambda x:x.sum(min_count=1)).reset_index(); chart(px.line(h,x='Match label',y=m,color='Character',markers=True,category_orders={'Match label':O},color_discrete_sequence=COLORS)); st.dataframe(g.size().rename('Active appearances'),use_container_width=True)

else:
 n=st.selectbox('Match',matches,format_func=lambda i:O[i-1]); y=D[D.Match.eq(n)]; y=y if field=='All' else y[y.Field.eq(field)]; m=st.selectbox('Metric',M); q=y.groupby(['Guild','Field'])[m].sum(min_count=1).reset_index(); chart(px.bar(q,x='Guild',y=m,color='Field',barmode='group',color_discrete_map={'Main':GOLD,'Secondary':BLUE})); st.dataframe(y[['Guild','Player','Job','Field']+M],hide_index=True,use_container_width=True)
