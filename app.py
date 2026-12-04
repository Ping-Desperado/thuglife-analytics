from pathlib import Path
import pandas as pd
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from roles import load_roles, manage, status
from parties import manage_parties
st.set_page_config(page_title='THUGLIFE Analytics',layout='wide')
M=['Kill','Assist','Player Damage','Building Damage','Heal','Endure','Deaths','Revive','Monster','Flag Repair','Boss Kill','Boss Damage']
O=['Salt888','Myst','TMZGuild #1','Onyx','TMZGuild #2','MoonShade']
GOLD='#D6B574'; BLUE='#6CA9D5'; COLORS=[GOLD,BLUE,'#81B9A1','#A997D4','#D58C83','#9BA8BB','#C2A17E','#72C6CF','#D3A5C5','#B4C47B']
st.markdown('''<style>.block-container{max-width:1500px;padding-top:2rem;padding-bottom:3rem} [data-testid="stMetric"]{background:#172333;border:1px solid #283648;border-radius:12px;padding:18px} [data-testid="stMetricValue"]{color:#D6B574;font-size:1.8rem} [data-testid="stSidebar"]{border-right:1px solid #283648} h1,h2,h3{letter-spacing:-.025em} </style>''',unsafe_allow_html=True)
DATA = Path(__file__).parent / 'data'
LEGACY_LABELS = dict(enumerate(O, 1))
@st.cache_data
def load(signature):
 d = pd.read_csv(DATA / 'master_dataset.csv')
 d['Match label'] = d.Match.map(LEGACY_LABELS).fillna(d.Opponent)
 d['Match Date'] = pd.to_datetime(d.Match.map({i: date(2026,10,25)+timedelta(weeks=i-1) for i in LEGACY_LABELS}))
 d['Match label'] = d['Match Date'].dt.strftime('%Y-%m-%d') + ' · ' + d['Match label']
 frames = [d]; errors = []; seen = set(); match_ids = {}; next_id = int(d.Match.max()) + 1
 for path in sorted(DATA.iterdir()):
  if path.suffix.lower() not in ('.xlsx','.csv','.tsv','.txt') or path.name == 'master_dataset.csv' or path.name.startswith(('match_','~$')): continue
  try:
   match = re.fullmatch(r'(\d{4}-\d{2}-\d{2})_(.+)_(Main|Secondary)', path.stem, re.I)
   if not match: raise ValueError('Expected YYYY-MM-DD_Opponent_Main or Secondary')
   day, opponent, field = match.groups(); day = date.fromisoformat(day); field = field.title()
   key = (day, opponent.casefold()); dataset = (*key, field)
   if dataset in seen: raise ValueError('Duplicate date/opponent/battlefield; first valid file retained')
   if path.suffix.lower() == '.xlsx': x = pd.read_excel(path, engine='openpyxl')
   else: x = pd.read_csv(path, sep=None, engine='python', encoding='utf-8-sig')
   x.columns = x.columns.astype(str).str.strip().str.replace(r'\s+', ' ', regex=True)
   required = ['Guild','Player','Job'] + M
   missing = set(required)-set(x.columns)
   if missing: raise ValueError('Missing columns: '+', '.join(sorted(missing)))
   x = x[required].dropna(how='all').copy()
   if x.empty: raise ValueError('No records')
   for c in ['Guild','Player','Job']:
    if x[c].isna().any(): raise ValueError('Missing '+c)
    x[c] = x[c].astype(str).str.strip()
    if x[c].eq('').any(): raise ValueError('Empty '+c)
   for c in M:
    raw = x[c].astype(str).str.replace(',','',regex=False).str.strip()
    x[c] = pd.to_numeric(raw, errors='coerce')
    if x[c].isna().any(): raise ValueError('Invalid numeric values: '+c)
   x = x.drop_duplicates()
   if x.duplicated(['Guild','Player','Job']).any(): raise ValueError('Conflicting duplicate character rows')
   if key not in match_ids: match_ids[key] = next_id; next_id += 1
   x['Match'] = match_ids[key]; x['Dataset'] = path.stem; x['Field'] = field; x['Opponent'] = opponent
   x['Match Date'] = pd.Timestamp(day); x['Match label'] = f'{day} · {opponent}'
   frames.append(x); seen.add(dataset)
  except Exception as exc: errors.append(f'{path.name}: {exc}')
 d = pd.concat(frames, ignore_index=True)
 d.loc[d.Guild.str.casefold().eq('thuglife'),'Guild'] = 'ThugLife'
 d['Active'] = d[M].ne(0).any(axis=1); d[M] = d[M].where(d[M]>=0)
 return d, errors
D, errors = load(tuple((f.name,f.stat().st_mtime_ns,f.stat().st_size) for f in sorted(DATA.iterdir()) if f.is_file()))
records, role_choices, role_ready = load_roles()
for col,key in [('Primary Role','primary_role'),('Secondary Role','secondary_role')]:
 D[col]=D.apply(lambda r: records.get(r.Player,{}).get(key,'Unassigned') if r.Guild=='ThugLife' else 'Unassigned',axis=1)
T=D[D.Guild.eq('ThugLife')]
labels=D.drop_duplicates('Match').set_index('Match')['Match label'].to_dict()
O=list(labels.values())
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
st.title('THUGLIFE Analytics V2.1')
st.caption(f'Guild League Statistics · {D.Match.nunique()} matches · {D.Dataset.nunique()} datasets · {len(D):,} records')
if errors:
 with st.expander(f'Data import warnings ({len(errors)})'):
  for error in errors: st.warning(error)
page=st.radio('Navigation',['Player Statistics','Ranking','Comparison','Match History','Overview','Role Management','Party Management','Database Status'],horizontal=True,label_visibility='collapsed')
if page=='Database Status':
 status(); st.stop()
if page=='Party Management':
 try: manage_parties(T,records,role_ready)
 except Exception: st.error('Party operation failed. Check database status or duplicate assignments.')
 st.stop()
if page=='Role Management':
 try: manage(T.Player.unique(),records,role_choices,role_ready)
 except Exception: st.error('Role operation failed. Check database status.')
 st.stop()
if not role_ready: st.caption('Role database not connected; statistics remain available.')
role_filter=st.multiselect('Primary Role (optional)',role_choices)
secondary_filter=st.multiselect('Secondary Role (optional)',role_choices)
field=st.radio('Battlefield',['Main','Secondary','All'],horizontal=True)
today = datetime.now(ZoneInfo('Asia/Bangkok')).date()
period = st.selectbox('Date range', ['Last 1 week','Last 2 weeks','Last 4 weeks','Last 8 weeks','Last 12 weeks','All time','Custom range'])
if period == 'All time':
 available = list(labels)
else:
 if period == 'Custom range':
  chosen = st.date_input('Match date range', (today-timedelta(days=6),today))
  if len(chosen)!=2: st.info('Select start and end dates.'); st.stop()
  start,end = chosen
 else:
  weeks = int(period.split()[1]); start,end = today-timedelta(days=7*weeks-1),today
 st.caption(f'{start:%d %b %Y} – {end:%d %b %Y} · Thailand time')
 available = D.loc[D['Match Date'].between(pd.Timestamp(start),pd.Timestamp(end)), 'Match'].drop_duplicates().tolist()
st.caption('Legacy match dates (25 Oct–29 Nov 2026) are estimated weekly dates, not verified match dates.')
with st.expander('Filter matches (optional)'):
 matches = st.multiselect('Matches', available, default=available, format_func=lambda i:labels[i], key='matches_'+str(available))
if not matches: st.info('No matches in this period. Select a longer date range.'); st.stop()
X=T[T.Match.isin(matches)]; X=X if field=='All' else X[X.Field.eq(field)]
if role_filter: X=X[X['Primary Role'].isin(role_filter)]
if secondary_filter: X=X[X['Secondary Role'].isin(secondary_filter)]
A=X[X.Active]; st.header(page)
if (X.empty or A.empty) and page not in ('Comparison','Match History'): st.info('No active records for this selection.'); st.stop()
if page=='Overview':
 st.subheader('Guild Role Distribution'); roles_count=A.drop_duplicates('Player')['Primary Role'].value_counts().rename_axis('Role').reset_index(name='Players'); chart(px.pie(roles_count,names='Role',values='Players',hole=.6))
 cards([('Matches',X.Match.nunique()),('Characters',A.Player.nunique()),('Kills',f'{A.Kill.sum():,.0f}'),('Revives',f'{A.Revive.sum():,.0f}')]); l,r=st.columns([1,1.35]);
 with l:
  st.subheader('Class distribution'); q=A.groupby('Job').size().reset_index(name='Appearances'); f=px.pie(q,names='Job',values='Appearances',hole=.72,color_discrete_sequence=COLORS); f.update_traces(textinfo='percent'); f.update_layout(annotations=[dict(text=f'{len(A):,}<br>records',x=.5,y=.5,showarrow=False,font_size=16)],legend=dict(orientation='v',x=1,y=.5)); chart(f)
 with r:
  st.subheader('Top players'); m=st.selectbox('Metric',M,key='overview_metric'); bars(rank(A,m),m)
 st.subheader('Guild performance by match'); m=st.selectbox('Trend metric',M,key='trend_metric'); trend(A,m); st.caption('Class distribution counts active battlefield appearances, not unique people. Trend uses totals per battlefield.')
elif page=='Ranking':
 l,r,s=st.columns(3); j=l.selectbox('Class',['All']+sorted(A.Job.unique())); m=r.selectbox('Metric',M); mode=s.selectbox('Aggregation',['Average','Total']); q=rank(A if j=='All' else A[A.Job.eq(j)],m,mode); st.subheader(f'Top 15 · {m}'); bars(q,m,15); q.index+=1; st.dataframe(q,use_container_width=True); st.caption('Average per active battlefield appearance. Deaths: lower is ranked first. No combined role score.')
elif page=='Player Statistics':
 p=st.selectbox('Character',sorted(X.Player.unique())); y=X[X.Player.eq(p)]; a=y[y.Active]; st.subheader(p); st.caption(' / '.join(y.Job.unique())+' · '+y['Primary Role'].iloc[0]+' / '+y['Secondary Role'].iloc[0]); cards([('Active appearances',len(a)),('Kills',f'{a.Kill.sum():,.0f}'),('Assists',f'{a.Assist.sum():,.0f}'),('Deaths',f'{a.Deaths.sum():,.0f}')]); m=st.selectbox('Performance metric',M); trend(a,m); st.subheader('All metrics'); st.dataframe(pd.DataFrame({'Total':a[M].sum(min_count=1),'Average / appearance':a[M].mean()}),use_container_width=True); st.subheader('Match records'); st.dataframe(y[['Match label','Field','Job','Active']+M],hide_index=True,use_container_width=True)
elif page=='Comparison':
 pool=D[D.Match.isin(matches) & D.Active]; pool=pool if field=='All' else pool[pool.Field.eq(field)]
 if role_filter: pool=pool[pool['Primary Role'].isin(role_filter)]
 if secondary_filter: pool=pool[pool['Secondary Role'].isin(secondary_filter)]
 guilds=st.multiselect('Guild (optional)',sorted(pool.Guild.unique()),default=['ThugLife'] if 'ThugLife' in pool.Guild.unique() else sorted(pool.Guild.unique())); pool=pool[pool.Guild.isin(guilds)]
 jobs=st.multiselect('Class (optional)',sorted(pool.Job.unique())); pool=pool[pool.Job.isin(jobs)] if jobs else pool
 pool=pool.copy(); pool['Character']=pool.Player+' · '+pool.Job+' · '+pool.Guild
 options=sorted(pool.Character.unique()); selected=st.multiselect('Search and select players — any class',options,max_selections=8)
 if not selected: st.info('Select two or more characters to compare.'); st.stop()
 a=pool[pool.Character.isin(selected)]; mode=st.radio('Values',['Average','Total'],horizontal=True); g=a.groupby('Character'); q=g[M].mean() if mode=='Average' else g[M].sum(min_count=1); q=q.reindex(selected)
 m=st.selectbox('Statistic',M); b=q[m].dropna().sort_values(ascending=m=='Deaths'); f=go.Figure(go.Bar(x=b.values,y=b.index,orientation='h',marker_color=[COLORS[selected.index(n)%len(COLORS)] for n in b.index],text=[f'{v:,.1f}' for v in b.values],textposition='auto')); f.update_yaxes(autorange='reversed',categoryorder='array',categoryarray=b.index.tolist()); chart(f,max(300,45*len(b)+90))
 st.subheader('Player Power Comparison')
 power_mode=st.radio('Power benchmark',['Overall Power','Class Power','Role Power'],horizontal=True)
 axes=st.multiselect('Power attributes',M,default=M[:8],key='power_axes')
 reference=D[D.Match.isin(matches) & D.Active].copy()
 if field!='All': reference=reference[reference.Field.eq(field)]
 reference['Character']=reference.Player+' · '+reference.Job+' · '+reference.Guild
 rg=reference.groupby(['Character','Job','Primary Role'])[M]
 ref=rg.mean() if mode=='Average' else rg.sum(min_count=1)
 ref=ref.reset_index()
 if len(axes)<3: st.info('Select at least three power attributes.')
 else:
  radar=go.Figure()
  labels=['Survival (low deaths)' if k=='Deaths' else k for k in axes]
  for i,n in enumerate(selected):
   job=a.loc[a.Character.eq(n),'Job'].iloc[0]
   role=a.loc[a.Character.eq(n),'Primary Role'].iloc[0]
   if power_mode=='Role Power' and role=='Unassigned':
    st.warning(n+' has no assigned role'); continue
   base=ref if power_mode=='Overall Power' else (ref[ref.Job.eq(job)] if power_mode=='Class Power' else ref[ref['Primary Role'].eq(role)])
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
 n=st.selectbox('Match',matches,format_func=lambda i:labels[i]); y=D[D.Match.eq(n)]; y=y if field=='All' else y[y.Field.eq(field)]; m=st.selectbox('Metric',M); q=y.groupby(['Guild','Field'])[m].sum(min_count=1).reset_index(); chart(px.bar(q,x='Guild',y=m,color='Field',barmode='group',color_discrete_map={'Main':GOLD,'Secondary':BLUE})); st.dataframe(y[['Guild','Player','Job','Field','Primary Role','Secondary Role']+M],hide_index=True,use_container_width=True)
