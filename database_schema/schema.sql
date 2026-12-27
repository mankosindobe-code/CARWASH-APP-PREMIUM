
-- CARWASH APP PREMIUM
-- Supabase database foundation

create extension if not exists pgcrypto;

create table if not exists public.businesses (
    id uuid primary key default gen_random_uuid(),
    business_name text not null,
    slogan text default 'WASH. SHINE. REPEAT.',
    currency text not null default 'ZAR',
    created_at timestamptz not null default now()
);

create table if not exists public.business_members (
    id uuid primary key default gen_random_uuid(),
    business_id uuid not null references public.businesses(id) on delete cascade,
    user_id uuid not null references auth.users(id) on delete cascade,
    role text not null check (role in ('boss', 'staff')),
    active boolean not null default true,
    created_at timestamptz not null default now(),
    unique (business_id, user_id)
);

create table if not exists public.customers (
    id uuid primary key default gen_random_uuid(),
    business_id uuid not null references public.businesses(id) on delete cascade,
    name text not null,
    phone text,
    registration text,
    vehicle text,
    created_at timestamptz not null default now()
);

create table if not exists public.services (
    id uuid primary key default gen_random_uuid(),
    business_id uuid not null references public.businesses(id) on delete cascade,
    name text not null,
    price numeric(10,2) not null check (price >= 0),
    active boolean not null default true,
    created_at timestamptz not null default now()
);

create table if not exists public.sales (
    id uuid primary key default gen_random_uuid(),
    business_id uuid not null references public.businesses(id) on delete cascade,
    customer_id uuid references public.customers(id) on delete set null,
    staff_user_id uuid not null references auth.users(id),
    service_name text not null,
    amount numeric(10,2) not null check (amount >= 0),
    payment_method text not null default 'Cash',
    created_at timestamptz not null default now()
);

create index if not exists idx_members_user
on public.business_members(user_id);

create index if not exists idx_customers_business
on public.customers(business_id);

create index if not exists idx_services_business
on public.services(business_id);

create index if not exists idx_sales_business_date
on public.sales(business_id, created_at);

-- Enable row-level security on all business tables.

alter table public.businesses enable row level security;
alter table public.business_members enable row level security;
alter table public.customers enable row level security;
alter table public.services enable row level security;
alter table public.sales enable row level security;

-- Helper: check whether the signed-in user belongs to a business.

create or replace function public.is_business_member(target_business uuid)
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
    select exists (
        select 1
        from public.business_members
        where business_id = target_business
          and user_id = (select auth.uid())
          and active = true
    );
$$;

-- Helper: check whether the signed-in user is the boss.

create or replace function public.is_business_boss(target_business uuid)
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
    select exists (
        select 1
        from public.business_members
        where business_id = target_business
          and user_id = (select auth.uid())
          and role = 'boss'
          and active = true
    );
$$;

revoke all on function public.is_business_member(uuid) from public;
revoke all on function public.is_business_boss(uuid) from public;

grant execute on function public.is_business_member(uuid) to authenticated;
grant execute on function public.is_business_boss(uuid) to authenticated;

-- Businesses: members can view their business.
create policy "Members can view their business"
on public.businesses
for select
to authenticated
using (public.is_business_member(id));

-- Only bosses can update business settings.
create policy "Bosses can update their business"
on public.businesses
for update
to authenticated
using (public.is_business_boss(id))
with check (public.is_business_boss(id));

-- Members can see their own membership records.
create policy "Members can view memberships"
on public.business_members
for select
to authenticated
using (user_id = (select auth.uid())
    or public.is_business_boss(business_id));

-- Only bosses can add or remove memberships.
create policy "Bosses can manage memberships"
on public.business_members
for all
to authenticated
using (public.is_business_boss(business_id))
with check (public.is_business_boss(business_id));

-- Customers: all business members can manage customer records.
create policy "Members can manage customers"
on public.customers
for all
to authenticated
using (public.is_business_member(business_id))
with check (public.is_business_member(business_id));

-- Services: members can view; bosses can manage.
create policy "Members can view services"
on public.services
for select
to authenticated
using (public.is_business_member(business_id));

create policy "Bosses can manage services"
on public.services
for all
to authenticated
using (public.is_business_boss(business_id))
with check (public.is_business_boss(business_id));

-- Sales: members can insert their own sales.
create policy "Members can create sales"
on public.sales
for insert
to authenticated
with check (
    public.is_business_member(business_id)
    and staff_user_id = (select auth.uid())
);

-- Bosses can view every sale in their business.
create policy "Bosses can view all sales"
on public.sales
for select
to authenticated
using (public.is_business_boss(business_id));

-- Staff can view only their own sales.
create policy "Staff can view own sales"
on public.sales
for select
to authenticated
using (
    staff_user_id = (select auth.uid())
    and public.is_business_member(business_id)
);

-- Bosses can update or delete sales.
create policy "Bosses can manage sales"
on public.sales
for update
to authenticated
using (public.is_business_boss(business_id))
with check (public.is_business_boss(business_id));

create policy "Bosses can delete sales"
on public.sales
for delete
to authenticated
using (public.is_business_boss(business_id));

-- Restrict table access to authenticated users.
grant select, update on public.businesses to authenticated;
grant select, insert, update, delete on public.business_members to authenticated;
grant select, insert, update, delete on public.customers to authenticated;
grant select, insert, update, delete on public.services to authenticated;
grant select, insert, update, delete on public.sales to authenticated;
