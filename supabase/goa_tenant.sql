-- =============================================================================
-- GOA ARTES MARCIALES MIXTAS — Tenant + catálogo de stock. Correr en el SQL Editor.
-- IDEMPOTENTE: se puede correr varias veces. No toca otros tenants.
-- Tienda: tienda.html (/t/goa). El comprador elige solo talle y cantidad.
--   · Talles: van en size_description con el prefijo "Talles:" (S, M, L, XL, XXL).
--     Si el producto tiene talles, el talle es obligatorio (tienda + create-preference).
--   · Fotos: public/assets/goa/<slug>.jpg (mockups), o subidas desde el panel.
--   · Un producto por color (Remera GOA Negra, Remera GOA Blanca, ...).
-- PRECIOS DE EJEMPLO, en centavos. En re-ejecuciones NO se pisan: se ajustan
-- desde el panel. Sin control de stock: un producto agotado se apaga desde el panel.
-- =============================================================================

-- ── Tenant ───────────────────────────────────────────────────────────────────
insert into public.tenants (slug, name, primary_color, secondary_color, logo_url, default_shipping_cost, active)
values ('goa', 'GOA Artes Marciales Mixtas', '#111111', '#D7262E', '/assets/goa/logo-goa-white.svg', 0, true)
on conflict (slug) do update
  set name = excluded.name, primary_color = excluded.primary_color,
      secondary_color = excluded.secondary_color, logo_url = excluded.logo_url, active = true;

-- ── Productos ────────────────────────────────────────────────────────────────
insert into public.products
  (tenant_id, name, slug, category, price, units_per_set, unit_label,
   material, size_description, elaboration_days, notes, active)
select t.id, p.name, p.slug, p.category, p.price, 1, 'unidad',
       p.material, p.size_description, null, p.notes, true
from (values
  -- Indumentaria (S a XXL)
  ('Remera GOA Negra',          'remera-negra',      'Remeras',  2500000, 'Algodón peinado 24/1',                'Talles: S, M, L, XL, XXL', 'Logo GOA al frente.'),
  ('Remera GOA Blanca',         'remera-blanca',     'Remeras',  2500000, 'Algodón peinado 24/1',                'Talles: S, M, L, XL, XXL', 'Logo GOA al frente.'),
  ('Remera GOA Roja',           'remera-roja',       'Remeras',  2500000, 'Algodón peinado 24/1',                'Talles: S, M, L, XL, XXL', 'Logo GOA al frente.'),
  ('Buzo GOA Negro',            'buzo-negro',        'Buzos',    5500000, 'Frisa, con capucha y bolsillo canguro', 'Talles: S, M, L, XL, XXL', 'Logo GOA al frente.'),
  ('Buzo GOA Rojo',             'buzo-rojo',         'Buzos',    5500000, 'Frisa, con capucha y bolsillo canguro', 'Talles: S, M, L, XL, XXL', 'Logo GOA al frente.'),
  ('Bermuda de Combate GOA Negra','bermuda-negra',   'Bermudas', 4000000, 'Microfibra elastizada, cintura con velcro', 'Talles: S, M, L, XL, XXL', 'Tajo lateral para patear sin restricción.'),
  ('Bermuda de Combate GOA Roja', 'bermuda-roja',    'Bermudas', 4000000, 'Microfibra elastizada, cintura con velcro', 'Talles: S, M, L, XL, XXL', 'Tajo lateral para patear sin restricción.'),
  ('Calza Corta GOA',           'calza-corta',       'Calzas',   3000000, 'Lycra deportiva de compresión',       'Talles: S, M, L, XL, XXL', 'Para usar debajo de la bermuda o sola.'),
  ('Calza Larga GOA',           'calza-larga',       'Calzas',   3800000, 'Lycra deportiva de compresión',       'Talles: S, M, L, XL, XXL', 'Ideal para grappling y no-gi.'),
  -- Equipamiento
  ('Guantes de Box GOA',        'guantes-box',       'Guantes',  7000000, 'Cuero sintético, cierre con abrojo',  'Talles: 10 OZ, 12 OZ, 14 OZ, 16 OZ', 'Elegí las onzas según tu peso y el uso (bolsa o sparring).'),
  ('Guantes de MMA GOA',        'guantes-mma',       'Guantes',  6000000, 'Cuero sintético, dedos libres',       'Talles: S, M, L, XL', 'Para bolsa, sparring y grappling.'),
  ('Tibiales GOA',              'tibiales',          'Tibiales', 5500000, 'Cuero sintético con empeine',         'Talles: S, M, L, XL', 'Protección de tibia y empeine.'),
  ('Vendas GOA',                'vendas',            'Vendas',   1200000, 'Algodón semielástico',                '4,5 m · par', 'Par de vendas con abrojo.'),
  ('Bucal GOA',                 'bucal',             'Bucales',   900000, 'Gel termomoldeable',                  'Único · con estuche', 'Se moldea con agua caliente.')
) as p(name, slug, category, price, material, size_description, notes)
cross join (select id from public.tenants where slug = 'goa') t
on conflict (tenant_id, slug) do update
  set name = excluded.name, category = excluded.category,
      material = excluded.material, size_description = excluded.size_description,
      notes = excluded.notes;
-- (precio y active NO se pisan en re-ejecuciones)

-- ── Control (solo lectura) ───────────────────────────────────────────────────
-- 1) Productos de GOA:
--    select slug, category, price/100 as precio, size_description, active
--    from products where tenant_id = (select id from tenants where slug='goa') order by category, slug;
-- 2) Productos de OTROS tenants que ahora pedirían talle (si dicen "talle" en size_description):
--    select t.slug, p.slug, p.size_description from products p join tenants t on t.id=p.tenant_id
--    where p.size_description ~* 'talles?' and t.slug <> 'goa';
-- 3) Columna variant en order_items (la agrega regalos_fase1.sql):
--    select column_name from information_schema.columns where table_name='order_items' and column_name='variant';
