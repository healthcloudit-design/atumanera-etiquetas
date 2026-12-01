-- =============================================================================
-- CATÁLOGO AUTOGESTIONABLE (para todos los tenants de Praxis Personaliza)
-- =============================================================================
-- IDEMPOTENTE y ADITIVO. Correr entero en Supabase > SQL Editor.
--   - products: foto, descripción y orden editables desde el panel
--   - storefront_settings: imágenes de portada (carrusel) por tenant
--   - bucket público product-images: fotos de productos y portada
-- Escriben solo los admins del tenant (o el superadmin). Lee cualquiera (la tienda es pública).

-- ── Admin del tenant ─────────────────────────────────────────────────────────
create or replace function private.is_tenant_admin(tid uuid)
returns boolean language sql stable security definer set search_path = '' as $$
  select private.is_platform_admin()
      or exists (select 1 from public.tenant_users
                 where user_id = auth.uid() and tenant_id = tid and role = 'admin');
$$;
grant execute on function private.is_tenant_admin(uuid) to authenticated;

-- ── Productos ────────────────────────────────────────────────────────────────
alter table public.products add column if not exists image_url   text;
alter table public.products add column if not exists description text;
alter table public.products add column if not exists sort_order  integer not null default 0;

-- ── Portada de la tienda ─────────────────────────────────────────────────────
create table if not exists public.storefront_settings (
  tenant_id  uuid primary key references public.tenants(id) on delete cascade,
  hero       jsonb not null default '[]'::jsonb,   -- [{ "url": "...", "link": "..." }]
  updated_at timestamptz not null default now()
);
alter table public.storefront_settings enable row level security;
drop policy if exists "storefront_settings_public_read" on public.storefront_settings;
create policy "storefront_settings_public_read" on public.storefront_settings for select using (true);
drop policy if exists "storefront_settings_admin_rw" on public.storefront_settings;
create policy "storefront_settings_admin_rw" on public.storefront_settings for all to authenticated
  using (private.is_tenant_admin(tenant_id)) with check (private.is_tenant_admin(tenant_id));

-- ── Fotos (bucket público, carpeta por tenant: <tenant_id>/...) ──────────────
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('product-images', 'product-images', true, 5242880,
        array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set
  public = true, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists "product_images_admin_insert" on storage.objects;
create policy "product_images_admin_insert" on storage.objects for insert to authenticated
  with check (bucket_id = 'product-images'
    and (storage.foldername(name))[1] ~ '^[0-9a-f-]{36}$'
    and private.is_tenant_admin(((storage.foldername(name))[1])::uuid));

drop policy if exists "product_images_admin_select" on storage.objects;
create policy "product_images_admin_select" on storage.objects for select to authenticated
  using (bucket_id = 'product-images'
    and (storage.foldername(name))[1] ~ '^[0-9a-f-]{36}$'
    and private.is_tenant_admin(((storage.foldername(name))[1])::uuid));

drop policy if exists "product_images_admin_delete" on storage.objects;
create policy "product_images_admin_delete" on storage.objects for delete to authenticated
  using (bucket_id = 'product-images'
    and (storage.foldername(name))[1] ~ '^[0-9a-f-]{36}$'
    and private.is_tenant_admin(((storage.foldername(name))[1])::uuid));

-- ── Verificación (opcional) ──────────────────────────────────────────────────
-- select column_name from information_schema.columns where table_name = 'products' and column_name in ('image_url','description','sort_order');
-- select id, public from storage.buckets where id = 'product-images';
