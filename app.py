import streamlit as st
import sqlite3, json, hashlib, secrets, hmac
from datetime import date, time
st.set_page_config(page_title='THUGLIFE V3 Prototype',layout='wide')
db=sqlite3.connect('thuglife_demo.sqlite3',timeout=20)
db.execute('CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT)')
def get(k,d):
 r=db.execute('SELECT value FROM state WHERE key=?',(k,)).fetchone(); return json.loads(r[0]) if r else d
def put(k,v):
 db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',(k,json.dumps(v,ensure_ascii=False))); db.commit()
def digest(p,s): return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(s),200000).hex()
def hashed(p):
 s=secrets.token_hex(16); return [s,digest(p,s)]
def verify(p,h): return hmac.compare_digest(digest(p,h[0]),h[1])
for k in ['access','admin']:
 if get(k,None) is None: put(k,hashed('123456789'))
roles=['Tank','Healer','DPS','CC','Dispel','Protector','Objective','Flexible']
if get('members',None) is None:
 put('members',[dict(id=i,name=f'Demo {i:03}',role=roles[(i-1)%7],status='Active',power=(i*37)%100,pin=hashed('123456789')) for i in range(1,151)])
if not st.session_state.get('access'):
 st.title('THUGLIFE Analytics V3.0 — Prototype')
 with st.form('gate'):
  p=st.text_input('Access Code',type='password'); go=st.form_submit_button('Enter')
 if go:
  if verify(p,get('access',[])): st.session_state.access=True; st.rerun()
  else: st.error('Invalid code')
 st.stop()
admin=st.session_state.get('admin',False)
with st.sidebar:
 st.title('THUGLIFE')
 if not admin:
  if st.button('Admin Login', use_container_width=True):
   st.session_state.show_admin_login=True; st.rerun()
 else:
  st.caption('Signed in as Admin')
  if st.button('Admin Logout', use_container_width=True):
   st.session_state.admin=False; st.session_state.show_admin_login=False; st.rerun()
 if st.button('Logout'):
  st.session_state.clear(); st.rerun()
 menus={'Dashboard':['Overview'],'Competitions':['Calendar','Match Results'],'Analytics':['Match Comparison'],'Guild Management':['Members','Leave History'],'Party Management':['Party Builder','Presets'],'My Account':['My Leave','Registration'],'Administration':['Settings']}
 if not admin: menus.pop('Administration')
 menu=st.radio('Menu',list(menus)); page=st.radio('Page',menus[menu])
if not admin and st.session_state.get('show_admin_login',False):
 _, center, _ = st.columns([1, 2, 1])
 with center:
  st.title('Admin Login')
  st.caption('Sign in to manage THUGLIFE Analytics')
  with st.form('login',clear_on_submit=False):
   u=st.text_input('Username'); p=st.text_input('Password',type='password'); go=st.form_submit_button('Login',use_container_width=True)
  if go:
   if u=='admin' and verify(p,get('admin',[])):
    st.session_state.admin=True; st.session_state.show_admin_login=False; st.rerun()
   else: st.error('Invalid credentials')
  if st.button('Cancel',use_container_width=True):
   st.session_state.show_admin_login=False; st.rerun()
 st.stop()
M=get('members',[]); E=get('events',[]); L=get('leaves',[]); R=get('registrations',[])
active=[m for m in M if m['status']=='Active']; names={m['id']:m['name'] for m in M}
st.title(page); st.caption('LOCAL PROTOTYPE • Synthetic demo data • Not connected to Supabase')
def choose_event():
 if not E: st.info('No competitions'); return None
 return st.selectbox('Match',E,format_func=lambda e:f"{e['date']} {e['time']} — {e['opponent']}")
def member_auth():
 if not active: return None
 m=st.selectbox('Character',active,format_func=lambda m:m['name']); p=st.text_input('Personal PIN',type='password'); return m if verify(p,m['pin']) else None
if page=='Overview':
 a,b,c=st.columns(3); a.metric('Active members',len(active)); b.metric('Matches',len(E)); c.metric('Leave records',len(L))
elif page=='Members':
 st.dataframe([{k:v for k,v in m.items() if k!='pin'} for m in M])
 if admin:
  with st.form('add'):
   n=st.text_input('Character name'); r=st.selectbox('Role',roles); p=st.text_input('Initial PIN',type='password'); go=st.form_submit_button('Add member')
  if go and n.strip() and p and not any(m['name'].casefold()==n.casefold() for m in M):
   M.append(dict(id=max(names,default=0)+1,name=n,role=r,status='Active',power=None,pin=hashed(p))); put('members',M); st.rerun()
  m=st.selectbox('Manage member',M,format_func=lambda m:m['name']); status=st.selectbox('Status',['Active','Inactive','Suspended','Left','Kicked']); reason=st.text_input('Reason')
  if st.button('Update status'):
   put('membership_history',get('membership_history',[])+[dict(member=m['id'],old=m['status'],new=status,date=str(date.today()),reason=reason)]); m['status']=status; put('members',M); st.rerun()
  st.dataframe(get('membership_history',[]))
elif page=='Calendar':
 st.dataframe(E)
 if admin:
  with st.form('event'):
   d=st.date_input('Date'); t=st.time_input('Time',time(20)); o=st.text_input('Opponent'); go=st.form_submit_button('Create match')
  if go and o.strip(): E.append(dict(id=max([e['id'] for e in E],default=0)+1,date=str(d),time=str(t),opponent=o)); put('events',E); st.rerun()
elif page in ['Match Results','Match Comparison']:
 e=choose_event()
 if e:
  if 'score' in e:
   a,b=e['score']; st.metric('THUGLIFE',f'{a:.2f}%'); st.metric(e['opponent'],f'{b:.2f}%'); st.write('WIN' if a>b else 'LOSE' if a<b else 'DRAW')
  if e.get('stats'): st.dataframe(e['stats']); st.bar_chart({ 'THUGLIFE':[x['THUGLIFE'] for x in e['stats']], 'Opponent':[x['Opponent'] for x in e['stats']]}) if False else None
  if admin and page=='Match Results':
   with st.form('result'):
    a=st.number_input('THUGLIFE %',0.,100.,float(e.get('score',[100,100])[0])); b=st.number_input('Opponent %',0.,100.,float(e.get('score',[100,100])[1])); rows=[]
    for metric in ['Kill','Assist','Player Damage','Building Damage','Heal','Endure','Deaths','Revive','Monster','Flag Repair','Boss Kill','Boss Damage']:
     x,y=st.columns(2); rows.append({'Metric':metric,'THUGLIFE':x.number_input(metric+' — THUGLIFE',min_value=0,key='a'+metric),'Opponent':y.number_input(metric+' — Opponent',min_value=0,key='b'+metric)})
    go=st.form_submit_button('Save result')
   if go: e.update(score=[a,b],stats=rows); put('events',E); st.rerun()
elif page=='My Leave':
 m=member_auth(); d=st.date_input('Start'); end=st.date_input('End'); reason=st.text_input('Reason')
 if st.button('Submit leave'):
  if m and end>=d: put('leaves',L+[dict(member=m['id'],start=str(d),end=str(end),reason=reason)]); st.success('Saved')
  else: st.error('Invalid PIN or dates')
 if m: st.dataframe([l for l in L if l['member']==m['id']])
elif page=='Leave History':
 if admin: st.dataframe([dict(l,character=names.get(l['member'])) for l in L])
 else: st.info('Admin only')
elif page=='Registration':
 e=choose_event(); m=member_auth(); status=st.selectbox('Availability',['Available','Late','Tentative','Unavailable'])
 if st.button('Confirm'):
  if e and m: put('registrations',[r for r in R if (r['match'],r['member'])!=(e['id'],m['id'])]+[dict(match=e['id'],member=m['id'],status=status)]); st.success('Saved')
  else: st.error('Select match and enter PIN')
elif page in ['Party Builder','Presets']:
 P=get('parties',[]); presets=get('presets',{})
 if page=='Presets':
  st.write(list(presets))
  if admin:
   n=st.text_input('Preset name')
   if st.button('Save current') and n: presets[n]=P; put('presets',presets); st.rerun()
   if presets:
    n=st.selectbox('Load preset',list(presets))
    if st.button('Load'): put('parties',presets[n]); st.rerun()
 else:
  e=choose_event() if E else None
  if admin:
   with st.form('partyadd'):
    field=st.selectbox('Battlefield',['Main','Secondary']); raid=st.text_input('Raid name'); n=st.text_input('Party name'); go=st.form_submit_button('Create party')
   if go and raid and n:
    if sum(p['field']==field and p['raid']==raid for p in P)>=10: st.error('Raid limit: 10 parties')
    else: P.append(dict(field=field,raid=raid,name=n,slots=[dict(role='Flexible',member=None,lock=False) for _ in range(5)])); put('parties',P); st.rerun()
   if P:
    idx=st.selectbox('Edit party',range(len(P)),format_func=lambda i:P[i]['field']+' / '+P[i]['raid']+' / '+P[i]['name']); party=P[idx]
    with st.form('editparty'):
     party['name']=st.text_input('Party name',party['name']); used={s['member'] for i,p in enumerate(P) if i!=idx for s in p['slots'] if s['member']}
     for i,s in enumerate(party['slots']):
      a,b,c=st.columns([2,3,1]); s['role']=a.selectbox(f'Role {i+1}',roles,index=roles.index(s['role'])); opts=[None]+[m['id'] for m in active if m['id'] not in used or m['id']==s['member']];
      if s['member'] not in opts: opts.append(s['member'])
      s['member']=b.selectbox(f'Player {i+1}',opts,index=opts.index(s['member']),format_func=lambda x:names.get(x,'Auto')); s['lock']=c.checkbox(f'Lock {i+1}',s['lock'])
     go=st.form_submit_button('Save party')
    if go:
     ids=[s['member'] for p in P for s in p['slots'] if s['member']]
     if len(ids)!=len(set(ids)) or any(s['lock'] and not s['member'] for p in P for s in p['slots']): st.error('Duplicate player or empty locked slot')
     else: put('parties',P); st.rerun()
   if st.button('Auto Formation'):
    P=get('parties',[]); blocked={l['member'] for l in L if e and l['start']<=e['date']<=l['end']}; blocked.update(r['member'] for r in R if e and r['match']==e['id'] and r['status']=='Unavailable'); used={s['member'] for p in P for s in p['slots'] if s['lock']}; eligible=[m for m in active if m['id'] not in blocked]; warnings=[]
    for p in P:
     for s in p['slots']:
      if s['lock'] and s['member'] not in {m['id'] for m in eligible}: warnings.append(names.get(s['member'],'Unknown')+' locked but unavailable')
    for s in sorted([s for p in P for s in p['slots'] if not s['lock']],key=lambda s:s['role']=='Flexible'):
     candidates=[m for m in eligible if m['id'] not in used and (s['role']=='Flexible' or m['role']==s['role'])]; candidates.sort(key=lambda m:m['power'] if m['power'] is not None else -1,reverse=True); s['member']=candidates[0]['id'] if candidates else None
     if s['member']: used.add(s['member'])
    put('parties',P); st.session_state.warnings=warnings
  for w in st.session_state.get('warnings',[]): st.warning(w)
  for p in P:
   with st.expander(p['field']+' / '+p['raid']+' / '+p['name'],expanded=True): st.table([dict(Role=s['role'],Player=names.get(s['member'],'Vacant'),Locked=s['lock']) for s in p['slots']])
elif page=='Settings' and admin:
 for k in ['access','admin']:
  with st.form(k):
   old=st.text_input('Current '+k,type='password'); new=st.text_input('New '+k,type='password'); go=st.form_submit_button('Change '+k)
  if go:
   if verify(old,get(k,[])) and len(new)>=9: put(k,hashed(new)); st.success('Changed')
   else: st.error('Invalid current code or new code too short')
