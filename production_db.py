import sqlite3
from supabase import create_client

class Database:
    def __init__(self, url, key):
        self.client = create_client(url, key)
        self.conn = sqlite3.connect(':memory:')
        self.conn.executescript('CREATE TABLE state(key TEXT PRIMARY KEY,value TEXT NOT NULL); CREATE TABLE admin_accounts(username TEXT PRIMARY KEY,password TEXT NOT NULL,super_admin INTEGER NOT NULL); CREATE UNIQUE INDEX owner ON admin_accounts(super_admin) WHERE super_admin=1;')
        self.active = False
        self.dirty = False
        self.refresh()
    def refresh(self):
        rows = self.client.table('thuglife_app_store').select('revision,payload').eq('id',1).execute().data
        if len(rows)!=1: raise RuntimeError('Missing application store; run setup SQL')
        self.revision=rows[0]['revision']; p=rows[0]['payload']
        self.conn.execute('DELETE FROM state'); self.conn.execute('DELETE FROM admin_accounts')
        self.conn.executemany('INSERT INTO state VALUES (?,?)',p.get('state',[]))
        self.conn.executemany('INSERT INTO admin_accounts VALUES (?,?,?)',p.get('admin_accounts',[]))
        self.conn.commit(); self.dirty=False
    @property
    def in_transaction(self): return self.active or self.dirty
    def execute(self, sql, args=()):
        if sql=='BEGIN IMMEDIATE':
            self.refresh(); self.active=True
            return self.conn.execute('BEGIN IMMEDIATE')
        result=self.conn.execute(sql,args)
        if sql.lstrip().upper().startswith(('INSERT','UPDATE','DELETE')): self.dirty=True
        return result
    def executemany(self,sql,rows):
        for row in rows: self.execute(sql,row)
    def commit(self):
        if self.dirty:
            payload={t:self.conn.execute('SELECT * FROM '+t).fetchall() for t in ('state','admin_accounts')}
            result=self.client.table('thuglife_app_store').update({'revision':self.revision+1,'payload':payload}).eq('id',1).eq('revision',self.revision).execute().data
            if len(result)!=1:
                self.rollback(); raise RuntimeError('Concurrent update: reload and retry')
            self.revision+=1
        self.conn.commit(); self.active=False; self.dirty=False
    def rollback(self):
        self.conn.rollback(); self.active=False; self.dirty=False
        self.refresh()

def connect(url,key): return Database(url,key)
