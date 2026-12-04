import psycopg
from psycopg.pq import TransactionStatus

class Database:
    def __init__(self, url):
        self.conn = psycopg.connect(url, autocommit=True, prepare_threshold=None, connect_timeout=10)
        self.conn.execute("SET search_path TO thuglife_production, pg_catalog")
    @property
    def in_transaction(self):
        return self.conn.info.transaction_status != TransactionStatus.IDLE
    def execute(self, sql, args=()):
        if sql == 'BEGIN IMMEDIATE':
            self.conn.execute('BEGIN')
            return self.conn.execute('LOCK TABLE state, admin_accounts IN SHARE ROW EXCLUSIVE MODE')
        if sql.startswith('INSERT OR REPLACE INTO state'):
            sql = sql.replace('INSERT OR REPLACE', 'INSERT', 1) + ' ON CONFLICT (key) DO UPDATE SET value=EXCLUDED.value'
        if sql.startswith('INSERT OR IGNORE'):
            sql = sql.replace('INSERT OR IGNORE', 'INSERT', 1) + ' ON CONFLICT DO NOTHING'
        return self.conn.execute(sql.replace('?', '%s'), args)
    def executemany(self, sql, rows):
        for row in rows: self.execute(sql, row)
    def commit(self):
        if self.in_transaction: self.conn.execute('COMMIT')
    def rollback(self):
        if self.in_transaction: self.conn.execute('ROLLBACK')

def connect(url):
    return Database(url)
