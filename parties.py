import streamlit as st
import pandas as pd
from roles import api,admin
from party_analysis import scores,AXES

def manage_parties(data,records,ready):
    st.header('Party Management'); edit=admin()
    if not ready: st.warning('Database unavailable'); return
    presets=api('party_presets'); missions=api('party_roles'); roles=api('roles'); role_names={r['id']:r['name'] for r in roles}; mission_names={r['id']:r['name'] for r in missions}
    if edit:
        with st.expander('Create preset'):
            with st.form('new_preset'):
                name=st.text_input('Preset name'); main=st.number_input('Main capacity',0,150,60); secondary=st.number_input('Secondary capacity',0,150,90); size=st.number_input('Party size',1,150,5); create=st.form_submit_button('Create')
            if create and name.strip(): api('party_presets','POST',{'name':name.strip(),'main_capacity':main,'secondary_capacity':secondary,'party_size':size}); st.rerun()
    if not presets: st.info('No presets yet'); return
    options={p['id']:p for p in presets}; pid=st.selectbox('Preset',list(options),format_func=lambda i:options[i]['name']+(' (Active)' if options[i]['is_active'] else '')); preset=options[pid]; filt={'preset_id':f'eq.{pid}'}
    parties=api('parties',params=filt); members=api('party_members',params=filt)
    if edit:
        with st.expander('Preset settings'):
            name=st.text_input('Rename preset',preset['name'],key=f'name{pid}')
            if st.button('Rename') and name.strip(): api('party_presets','PATCH',{'name':name.strip()},{'id':f'eq.{pid}'}); st.rerun()
            if st.button('Activate preset'):
                api('party_presets','PATCH',{'is_active':False},{'is_active':'eq.true'}); api('party_presets','PATCH',{'is_active':True},{'id':f'eq.{pid}'}); st.rerun()
            confirm=st.checkbox('Confirm deletion of preset and members')
            if st.button('Delete preset',disabled=not confirm): api('party_presets','DELETE',params={'id':f'eq.{pid}'}); st.rerun()
        with st.expander('Add party / mission'):
            with st.form('party_add'):
                field=st.selectbox('Battlefield',['Main','Secondary']); number=st.number_input('Party number',1,150); name=st.text_input('Party name'); mission=st.selectbox('Mission',[None]+list(mission_names),format_func=lambda x:mission_names.get(x,'Unassigned')); add=st.form_submit_button('Add party')
            if add: api('parties','POST',{'preset_id':pid,'party_number':number,'party_name':name,'battlefield':field,'party_role_id':mission}); st.rerun()
            new=st.text_input('Custom mission')
            if st.button('Add mission') and new.strip(): api('party_roles','POST',{'name':new.strip()}); st.rerun()
    assigned={m['player'] for m in members}; roster=sorted(data.Player.unique()); st.caption(f'Assigned: {len(assigned)} | Reserve: {len(set(roster)-assigned)}')
    for field in ['Main','Secondary']:
        group=[p for p in parties if p['battlefield']==field]; count=sum(m['party_id'] in {p['id'] for p in group} for m in members); cap=preset[field.lower()+'_capacity']; st.subheader(f'{field} — {count}/{cap}')
        for p in sorted(group,key=lambda p:p['party_number']):
            pm=[m for m in members if m['party_id']==p['id']]; ident=p['id']
            with st.expander(f"{p['party_number']} · {p.get('party_name') or 'Party'} · {mission_names.get(p['party_role_id'],'Unassigned')} · {len(pm)}/{preset['party_size']}"):
                st.dataframe([{'Slot':m['slot_number'],'Player':m['player'],'Job':m.get('job'),'Role':role_names.get(m.get('assigned_role_id'),'Unassigned'),'Leader':m['is_leader']} for m in sorted(pm,key=lambda m:m['slot_number'])],hide_index=True)
                if edit:
                    available=sorted(set(roster)-assigned); slots=sorted(set(range(1,preset['party_size']+1))-{m['slot_number'] for m in pm})
                    if available and slots and count<cap:
                        with st.form(f'member{ident}'):
                            player=st.selectbox('Player',available); role=st.selectbox('Assigned role',[None]+list(role_names),format_func=lambda x:role_names.get(x,'Unassigned')); slot=st.selectbox('Slot',slots); leader=st.checkbox('Leader',disabled=any(m['is_leader'] for m in pm)); add=st.form_submit_button('Assign')
                        if add: api('party_members','POST',{'party_id':ident,'preset_id':pid,'guild':'THUGLIFE','player':player,'job':str(data[data.Player.eq(player)].sort_values('Match Date').Job.iloc[-1]),'assigned_role_id':role,'slot_number':slot,'is_leader':leader}); st.rerun()
                    if pm:
                        remove=st.selectbox('Remove member',[m['id'] for m in pm],format_func=lambda i:next(m['player'] for m in pm if m['id']==i),key=f'rem{ident}')
                        if st.button('Remove',key=f'del{ident}'): api('party_members','DELETE',params={'id':f'eq.{remove}'}); st.rerun()
    st.subheader('Reserve'); st.write(', '.join(sorted(set(roster)-assigned)) or 'None')
    st.download_button('Export lineup CSV',pd.DataFrame(members).to_csv(index=False),'lineup.csv')
    st.subheader('Party Power'); dates=sorted(data['Match Date'].dropna().unique()); selected=st.multiselect('Analysis matches (dates)',dates,default=dates[-1:],format_func=lambda d:pd.Timestamp(d).strftime('%Y-%m-%d')); frame=scores(data[data['Match Date'].isin(selected)],members,parties); st.dataframe(frame,hide_index=True); st.caption('Average player percentile; missing records excluded. CC and dispel are not measured.')
    if not frame.empty: st.bar_chart(frame.set_index('Party')[list(AXES)])
    if edit:
        with st.form('snapshot'):
            day=st.date_input('Match date'); opponent=st.text_input('Opponent'); save=st.form_submit_button('Save match lineup')
        if save and opponent.strip(): api('match_lineups','POST',{'match_date':str(day),'opponent':opponent,'preset_id':pid,'lineup_snapshot':{'preset':preset,'parties':parties,'members':members}}); st.success('Snapshot saved')
