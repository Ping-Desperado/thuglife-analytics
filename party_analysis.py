import pandas as pd
AXES={'Offensive':['Player Damage','Kill','Assist'],'Defensive':['Endure','Deaths'],'Healing':['Heal'],'Recovery':['Revive'],'Siege':['Building Damage'],'Boss Control':['Boss Kill','Boss Damage'],'Objective':['Monster','Flag Repair']}
def scores(data,members,parties):
    metrics=[m for v in AXES.values() for m in v]
    base=data[data.Active].groupby('Player')[metrics].mean()
    ranks=base.rank(pct=True)*100; ranks['Deaths']=base['Deaths'].rank(ascending=False,pct=True)*100
    for m in metrics:
        if m!='Deaths': ranks.loc[base[m].eq(0),m]=0
    result=[]
    for p in parties:
        names=[m['player'] for m in members if m['party_id']==p['id']]; subset=ranks.reindex(names)
        row={'Party':p.get('party_name') or str(p['party_number']),'Field':p['battlefield'],'Members':len(names),'Measured':int(subset.notna().any(axis=1).sum())}
        for axis,cols in AXES.items(): row[axis]=subset[cols].mean(axis=1).mean()
        result.append(row)
    return pd.DataFrame(result)
