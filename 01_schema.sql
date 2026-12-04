BEGIN;
CREATE TABLE IF NOT EXISTS public.thuglife_app_store (
 id integer PRIMARY KEY CHECK (id=1),
 revision bigint NOT NULL DEFAULT 0,
 payload jsonb NOT NULL DEFAULT '{"state":[],"admin_accounts":[]}'::jsonb
);
ALTER TABLE public.thuglife_app_store ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.thuglife_app_store FROM PUBLIC, anon, authenticated;
GRANT SELECT, UPDATE ON public.thuglife_app_store TO service_role;
INSERT INTO public.thuglife_app_store(id) VALUES (1) ON CONFLICT DO NOTHING;
COMMIT;
NOTIFY pgrst, 'reload schema';
