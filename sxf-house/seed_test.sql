-- Supabase sxf_draft'ga 2026-12-15 da yuklangan SOXTA test ma'lumoti.
-- Jadval SQL ichida qayta hisoblanadi (calc.js'dan mustaqil), natija expected_test.json bilan solishtiriladi.
insert into sxf_draft.objects(code,name,status) values ('TEST','Test obyekt (soxta)','qurilish');
insert into sxf_draft.blocks(object_id,name,floors) select id,'T-blok',5 from sxf_draft.objects where code='TEST';
insert into sxf_draft.units(block_id,floor,number,rooms,area_m2,price_per_m2,status)
select b.id, v.f, v.n, v.r, v.a, 1000, v.s from sxf_draft.blocks b,
(values (2,'201',1,42.3,'sotilgan'),(2,'202',2,61.8,'bo''sh'),(2,'203',3,84.5,'sotilgan'),(3,'301',1,42.3,'sotilgan'),(3,'302',2,61.8,'sotilgan'),(3,'303',3,84.5,'sotilgan'),(4,'401',1,42.3,'sotilgan'),(4,'402',2,61.8,'bo''sh'),(4,'403',3,84.5,'sotilgan'),(5,'501',1,42.3,'sotilgan'),(5,'502',2,61.8,'sotilgan'),(5,'503',3,84.5,'bo''sh')) v(f,n,r,a,s)
where b.name='T-blok';
insert into sxf_draft.clients(full_name,source) select 'Test mijoz '||g,'test' from generate_series(1,9) g;
insert into sxf_draft.contracts(number,client_id,unit_id,signed_on,total,down_payment,months)
select 'TEST-'||v.k, cl.id, u.id, v.d::date, v.t, round(v.t*0.3,2), v.m
from (values (1,'201','2025-12-05',42300,18),(2,'203','2026-02-05',84500,18),(3,'301','2026-05-05',42300,12),(4,'302','2026-06-05',61800,18),(5,'303','2026-05-05',84500,12),(6,'401','2025-11-05',42300,18),(7,'403','2026-03-05',84500,12),(8,'501','2026-07-05',42300,18),(9,'502','2026-08-05',61800,18)) v(k,n,d,t,m)
join sxf_draft.units u on u.number=v.n join sxf_draft.blocks b on b.id=u.block_id and b.name='T-blok'
join sxf_draft.clients cl on cl.full_name='Test mijoz '||v.k;
insert into sxf_draft.installments(contract_id,no,due_date,amount)
select c.id, 0, c.signed_on, c.down_payment from sxf_draft.contracts c where c.number like 'TEST-%'
union all
select c.id, g, (c.signed_on + make_interval(months => g))::date,
  case when g < c.months then floor((c.total-c.down_payment)/c.months/10)*10
       else (c.total-c.down_payment) - floor((c.total-c.down_payment)/c.months/10)*10*(c.months-1) end
from sxf_draft.contracts c cross join lateral generate_series(1,c.months) g where c.number like 'TEST-%';
insert into sxf_draft.payments(contract_id,paid_on,amount,method)
select i.contract_id, i.due_date, i.amount, 'bank' from sxf_draft.installments i join sxf_draft.contracts c on c.id=i.contract_id
where c.number in ('TEST-1','TEST-3','TEST-6','TEST-9') and i.due_date <= date '2026-12-15'
   or (i.no=0 and c.number in ('TEST-2','TEST-4','TEST-5','TEST-7','TEST-8'))
union all
select c.id, date '2026-12-15', 1234.50, 'bank' from sxf_draft.contracts c where c.number in ('TEST-2','TEST-4','TEST-5','TEST-8');
