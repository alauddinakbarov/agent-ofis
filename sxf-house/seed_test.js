// Test ma'lumoti (soxta): sxf_draft uchun SQL va kutilgan qarzdorlik natijasi.
// node sxf-house/seed_test.js 2026-12-15 > seed.sql   (expected.json ham yoziladi)
const fs = require('fs'), path = require('path');
const S = require('./calc.js');
const TODAY = process.argv[2];
if (!TODAY) throw new Error('Sana bering: YYYY-MM-DD');

let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const q = (s) => `'${String(s).replace(/'/g, "''")}'`;
const out = ['begin;', "insert into sxf_draft.objects(code,name,status) values ('TEST','Test obyekt (soxta)','qurilish');",
  "insert into sxf_draft.blocks(object_id,name,floors) select id,'T-blok',5 from sxf_draft.objects where code='TEST';"];
const expected = {};
const PLAN = [42.3, 61.8, 84.5];
let k = 0;
for (let f = 2; f <= 5; f++) PLAN.forEach((a, i) => {
  const no = `${f}0${i + 1}`, sold = rnd() < 0.6;
  out.push(`insert into sxf_draft.units(block_id,floor,number,rooms,area_m2,price_per_m2,status) select b.id,${f},${q(no)},${i + 1},${a},1000,${q(sold ? 'sotilgan' : "bo'sh")} from sxf_draft.blocks b where b.name='T-blok';`);
  if (!sold) return;
  k++;
  const num = `TEST-${k}`;
  const total = S.unitPrice({ area: a, pricePerM2: 1000 });
  const months = [12, 18, 24][Math.floor(rnd() * 3)];
  const start = S.addMonths('2025-09-05', Math.floor(rnd() * 12));
  const sch = S.buildSchedule({ total, downPct: 30, months, start, roundTo: 10 });
  const pays = []; const behave = rnd();
  sch.forEach((r) => { if (S.daysBetween(r.due, TODAY) >= 0 && (r.no === 0 || behave < 0.35)) pays.push({ date: r.due, amount: r.amount }); });
  if (behave >= 0.35 && behave < 0.7) pays.push({ date: TODAY, amount: 1234.5 });
  out.push(`insert into sxf_draft.clients(full_name,source) values (${q('Test mijoz ' + k)},'test');`);
  out.push(`insert into sxf_draft.contracts(number,client_id,unit_id,signed_on,total,down_payment,months) select ${q(num)},(select max(id) from sxf_draft.clients),u.id,${q(start)},${total},${sch[0].amount},${months} from sxf_draft.units u join sxf_draft.blocks b on b.id=u.block_id where b.name='T-blok' and u.number=${q(no)};`);
  out.push(`insert into sxf_draft.installments(contract_id,no,due_date,amount) select c.id,v.no,v.d::date,v.a from sxf_draft.contracts c, (values ${sch.map((r) => `(${r.no},${q(r.due)},${r.amount})`).join(',')}) v(no,d,a) where c.number=${q(num)};`);
  if (pays.length) out.push(`insert into sxf_draft.payments(contract_id,paid_on,amount,method) select c.id,v.d::date,v.a,'bank' from sxf_draft.contracts c, (values ${pays.map((p) => `(${q(p.date)},${p.amount})`).join(',')}) v(d,a) where c.number=${q(num)};`);
  const st = S.debtStatus(sch, pays, TODAY);
  expected[num] = { overdue: st.overdue, buckets: st.buckets, maxDaysLate: st.maxDaysLate };
});
out.push('commit;');
fs.writeFileSync(path.join(__dirname, 'expected_test.json'), JSON.stringify(expected, null, 1));
process.stdout.write(out.join('\n') + '\n');
