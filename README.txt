Production candidate — NOT live-tested.
1. Back up existing Supabase. Run 01_schema.sql in SQL Editor. It creates an isolated schema in the existing project; does not delete or migrate public tables.
2. Set DATABASE_URL using Supabase session pooler connection string (port 5432), INITIAL_ADMIN_PASSWORD (12+ characters), and optional DISCORD_WEBHOOK_URL in Streamlit Secrets. Do not commit real secrets.
3. Install requirements and run streamlit run app.py. Sign in as admin with initial password. Remove initial password secret after successful setup.
4. Verify empty dashboard, add test member, test login and match workflow in staging before public launch. No synthetic data is seeded.
5. Historical import SQL will be prepared after receiving real source data. Do not import into existing public tables without schema mapping.
Limitations: PostgreSQL adapter preserves existing JSON state architecture, not normalized public tables. No live database or browser test. Existing application authorization and concurrent read-modify-write paths require review before public launch.
