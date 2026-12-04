import streamlit as st
import requests, hmac
DEFAULT=['Unassigned','Tank','DPS','CC','Support','Healer','Dispel','Protector','Objective']
TABLES=['roles','player_roles','role_history','party_roles','party_presets','parties','party_members','match_lineups','role_requirements','power_weights']
def api(table, method='GET', data=None, params=None):
    if method!='GET' and not st.session_state.get('role_admin'): raise PermissionError('Admin required')
    s=st.secrets['supabase']; key=s['key']; headers={'apikey':key,'Prefer':'return=representation,resolution=merge-duplicates'}
    if not key.startswith('sb_secret_'): headers['Authorization']='Bearer '+key
    r=requests.request(method,s['url'].rstrip('/')+'/rest/v1/'+table,headers=headers,json=data,params=params,timeout=15)
    if not r.ok: raise RuntimeError(f'{table}: HTTP {r.status_code}')
    return r.json() if r.content else []
def admin():
    if st.session_state.get('role_admin'):
        if st.button('Admin logout'): st.session_state.role_admin=False; st.rerun()
        return True
    with st.expander('Admin login'):
        with st.form('admin_login'):
            u=st.text_input('Username'); p=st.text_input('Password',type='password'); submit=st.form_submit_button('Login')
        if submit:
            try:
                a=st.secrets['admin']; ok=hmac.compare_digest(u.encode(),str(a['username']).encode()) and hmac.compare_digest(p.encode(),str(a['password']).encode())
                if ok: st.session_state.role_admin=True; st.rerun()
                else: st.error('Invalid credentials')
            except KeyError: st.error('Admin secrets missing')
    return False
def load_roles():
    try:
        roles=api('roles'); names={r['id']:r['name'] for r in roles}; rows=api('player_roles',params={'guild':'eq.THUGLIFE'})
        return {r['player']:{**r,'primary_role':names.get(r['primary_role_id'],'Unassigned'),'secondary_role':names.get(r['secondary_role_id'],'Unassigned')} for r in rows}, ['Unassigned']+[r['name'] for r in roles if r['is_active']], True
    except Exception: return {},DEFAULT,False
def manage(players,records,choices,ready):
    st.header('Role Management'); writable=admin()
    if not ready: st.error('Database unavailable. See Database Status.'); return
    st.dataframe([{'Player':p,'Primary Role':records.get(p,{}).get('primary_role','Unassigned'),'Secondary Role':records.get(p,{}).get('secondary_role','Unassigned')} for p in sorted(players)],hide_index=True)
    if not writable: return
    roles=api('roles'); ids={r['name']:r['id'] for r in roles}; ids['Unassigned']=None
    with st.form('new_role'):
        name=st.text_input('New role'); add=st.form_submit_button('Add role')
    if add and name.strip(): api('roles','POST',{'name':name.strip()}); st.rerun()
    p=st.selectbox('Player',sorted(players)); old=records.get(p,{})
    with st.form('assign'):
        a=st.selectbox('Primary',choices,index=choices.index(old.get('primary_role')) if old.get('primary_role') in choices else 0)
        b=st.selectbox('Secondary',choices,index=choices.index(old.get('secondary_role')) if old.get('secondary_role') in choices else 0)
        save=st.form_submit_button('Save roles')
    if save:
        if a==b and a!='Unassigned': st.error('Choose distinct roles'); return
        payload={'guild':'THUGLIFE','player':p,'primary_role_id':ids[a],'secondary_role_id':ids[b]}
        row=api('player_roles','POST',payload,{'on_conflict':'guild,player'})[0]
        api('role_history','POST',{'player_role_id':row['id'],'old_data':old or None,'new_data':row,'changed_by':str(st.secrets['admin']['username'])}); st.rerun()
    if st.checkbox('History'): st.dataframe(api('role_history',params={'order':'changed_at.desc','limit':500}))
def status():
    st.header('Database Status')
    if not admin(): return
    if st.button('Test database connection'):
        for t in TABLES:
            try: api(t,params={'limit':1}); st.success(t+' — Read OK')
            except Exception as e: st.error(t+' — '+str(e) if isinstance(e,RuntimeError) else t+' — Connection failed')
        st.caption('Read checks only. Write access is verified when saving records.')
