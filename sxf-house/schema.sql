-- SXF House — Supabase sxemasi (QORALAMA, hali qo'llanmagan).
-- Alohida `sxf_draft` sxemasida: mavjud public jadvallarga tegmaydi.
-- Qo'llash faqat egasining tasdig'idan keyin. Shaxsiy ma'lumot minimal:
-- pasport/ID raqamlari bazaga yozilmaydi, faqat Drive'dagi shartnoma havolasi.

create schema if not exists sxf_draft;
set search_path = sxf_draft;

-- 1. Obyektlar registri
create table objects (
  id          bigint generated always as identity primary key,
  code        text unique not null,          -- masalan 'VG' (Voxa Gavhari)
  name        text not null,
  address     text,
  status      text not null default 'loyiha' check (status in ('loyiha','qurilish','topshirilgan','to''xtatilgan')),
  start_date  date,
  plan_finish date,
  created_at  timestamptz not null default now()
);

create table blocks (
  id         bigint generated always as identity primary key,
  object_id  bigint not null references objects(id) on delete restrict,
  name       text not null,                  -- '1-blok'
  floors     int check (floors > 0),
  unique (object_id, name)
);

-- 2. Kvartiralar bazasi
create table units (
  id           bigint generated always as identity primary key,
  block_id     bigint not null references blocks(id) on delete restrict,
  floor        int not null,
  number       text not null,
  rooms        int,
  area_m2      numeric(8,2) not null check (area_m2 > 0),
  price_per_m2 numeric(12,2),                -- valyuta: currency
  currency     text not null default 'USD' check (currency in ('USD','UZS')),
  status       text not null default 'bo''sh' check (status in ('bo''sh','band','sotilgan','sotuvda_emas')),
  unique (block_id, number)
);

-- 3. CRM: mijozlar va murojaatlar
create table clients (
  id          bigint generated always as identity primary key,
  full_name   text not null,
  phone       text,                          -- faqat CRM ichida, ochiq saytga chiqmaydi
  telegram    text,
  source      text,                          -- instagram, telegram, tavsiya, ofis...
  consent_at  timestamptz,                   -- shaxsiy ma'lumotga rozilik sanasi
  created_at  timestamptz not null default now()
);

create table deals (
  id          bigint generated always as identity primary key,
  client_id   bigint not null references clients(id) on delete restrict,
  unit_id     bigint references units(id),
  stage       text not null default 'yangi' check (stage in ('yangi','aloqa','ko''rish','band','shartnoma','yo''qotildi')),
  manager     text,
  next_action date,
  note        text,
  created_at  timestamptz not null default now()
);

-- 4. Shartnomalar va to'lov jadvali
create table contracts (
  id            bigint generated always as identity primary key,
  number        text unique not null,
  deal_id       bigint references deals(id),
  client_id     bigint not null references clients(id) on delete restrict,
  unit_id       bigint not null references units(id) on delete restrict,
  signed_on     date not null,
  total         numeric(14,2) not null check (total > 0),
  currency      text not null default 'USD',
  down_payment  numeric(14,2) not null default 0 check (down_payment >= 0),
  months        int not null default 0 check (months >= 0),
  doc_url       text,                        -- Drive'dagi skan (bazada nusxa yo'q)
  legal_ok_by   text,                        -- yurist tasdig'i (kim)
  status        text not null default 'faol' check (status in ('faol','yopilgan','bekor')),
  check (down_payment <= total)
);

create table installments (
  id           bigint generated always as identity primary key,
  contract_id  bigint not null references contracts(id) on delete cascade,
  no           int not null,                 -- 0 = boshlang'ich
  due_date     date not null,
  amount       numeric(14,2) not null check (amount > 0),
  unique (contract_id, no)
);

create table payments (
  id           bigint generated always as identity primary key,
  contract_id  bigint not null references contracts(id) on delete restrict,
  paid_on      date not null,
  amount       numeric(14,2) not null check (amount > 0),
  method       text check (method in ('naqd','bank','karta','boshqa')),
  receipt_no   text,
  created_at   timestamptz not null default now()
);

-- 5. Smeta, ta'minot va xarajatlar
create table suppliers (
  id     bigint generated always as identity primary key,
  name   text not null,
  kind   text check (kind in ('material','usta','texnika','xizmat'))
);

create table estimate_lines (
  id         bigint generated always as identity primary key,
  object_id  bigint not null references objects(id),
  stage      text not null,                  -- poydevor, karkas, tom...
  item       text not null,
  unit       text,
  qty        numeric(14,3),
  plan_cost  numeric(16,2) not null default 0,
  approved_by text                           -- smetachi/muhandis tasdig'i
);

create table ledger (
  id          bigint generated always as identity primary key,
  object_id   bigint references objects(id),
  entry_date  date not null,
  kind        text not null check (kind in ('kirim','chiqim')),
  category    text not null,                 -- Material, Usta, Texnika ijarasi, Mijozlardan...
  amount      numeric(16,2) not null check (amount > 0),
  currency    text not null default 'UZS',
  supplier_id bigint references suppliers(id),
  contract_id bigint references contracts(id),
  note        text
);

-- Qarzdorlik ko'rinishi (shartnoma bo'yicha)
create view contract_balance as
select c.id as contract_id, c.number, c.total,
       coalesce((select sum(p.amount) from payments p where p.contract_id = c.id), 0) as paid,
       coalesce((select sum(i.amount) from installments i where i.contract_id = c.id and i.due_date < current_date), 0) as due_to_date
from contracts c;

-- Ochiq sayt uchun xavfsiz ko'rinish: shaxsiy va to'lov ma'lumotisiz
create view public_units with (security_invoker = true) as
select b.name as block, u.floor, u.number, u.rooms, u.area_m2, u.status
from units u join blocks b on b.id = u.block_id;

-- Hamma jadvalda RLS yoqiladi; siyosatlar rollar aniq bo'lgach qo'shiladi.
do $$ declare t text; begin
  for t in select tablename from pg_tables where schemaname = 'sxf_draft' loop
    execute format('alter table sxf_draft.%I enable row level security', t);
  end loop;
end $$;
