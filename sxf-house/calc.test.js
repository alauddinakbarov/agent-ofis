// node --test sxf-house/calc.test.js   — faqat test ma'lumotlari
const test = require('node:test');
const assert = require('node:assert/strict');
const S = require('./calc.js');

const sum = (rows) => Math.round(rows.reduce((s, r) => s + r.amount * 100, 0)) / 100;

test('kvartira narxi: maydon × narx, chegirma', () => {
  assert.equal(S.unitPrice({ area: 65.4, pricePerM2: 1000 }), 65400);
  assert.equal(S.unitPrice({ area: 72.35, pricePerM2: 950, discountPct: 5 }), 65295.88);
  assert.throws(() => S.unitPrice({ area: 0, pricePerM2: 1000 }));
  assert.throws(() => S.unitPrice({ area: 50, pricePerM2: 1000, discountPct: 100 }));
});

test('jadval: 30% boshlang\'ich, 12 oy, yig\'indi = summa', () => {
  const r = S.buildSchedule({ total: 65400, downPct: 30, months: 12, start: '2026-01-15' });
  assert.equal(r.length, 13);
  assert.equal(r[0].amount, 19620);
  assert.equal(r[1].due, '2026-02-15');
  assert.equal(r[12].due, '2027-01-15');
  assert.equal(sum(r), 65400);
});

test('jadval: bo\'linmaydigan summa — qoldiq oxirgi oyga', () => {
  const r = S.buildSchedule({ total: 10000, down: 0, months: 3, start: '2026-03-01' });
  assert.deepEqual(r.map((x) => x.amount), [3333, 3333, 3334]);
  assert.equal(sum(r), 10000);
});

test('jadval: oy oxiri (31-yanvar → 28-fevral, kabisa yili 29)', () => {
  assert.equal(S.addMonths('2026-01-31', 1), '2026-02-28');
  assert.equal(S.addMonths('2028-01-31', 1), '2028-02-29');
  assert.equal(S.addMonths('2026-11-30', 3), '2027-02-28');
});

test('jadval: muddatsiz = to\'liq to\'lov; xato kirishlar', () => {
  const r = S.buildSchedule({ total: 50000, down: 0, months: 0, start: '2026-05-01' });
  assert.equal(r.length, 1); assert.equal(r[0].amount, 50000);
  assert.throws(() => S.buildSchedule({ total: 100, down: 200, months: 2, start: '2026-01-01' }));
  assert.throws(() => S.buildSchedule({ total: 100, down: 0, months: 1.5, start: '2026-01-01' }));
});

test('to\'lov taqsimoti FIFO va ortiqcha to\'lov', () => {
  const sch = S.buildSchedule({ total: 1000, down: 400, months: 3, start: '2026-01-10' });
  const { rows, overpaid } = S.allocate(sch, [{ amount: 500 }, { amount: 150 }]);
  assert.deepEqual(rows.map((r) => r.remaining), [0, 0, 150, 200]);
  assert.equal(overpaid, 0);
  assert.equal(S.allocate(sch, [{ amount: 1100 }]).overpaid, 100);
});

test('qarzdorlik: aging guruhlari va holat', () => {
  const sch = S.buildSchedule({ total: 1300, down: 400, months: 3, start: '2026-01-10' });
  // muddatlar: 01-10 (400), 02-10, 03-10, 04-10 (300 dan)
  const d = S.debtStatus(sch, [{ amount: 400 }], '2026-04-20');
  assert.equal(d.overdue, 900);
  assert.equal(d.buckets['61-90'], 300); // 02-10 → 69 kun
  assert.equal(d.buckets['31-60'], 300); // 03-10 → 41 kun
  assert.equal(d.buckets['1-30'], 300);  // 04-10 → 10 kun
  assert.equal(d.status, 'jiddiy qarz');
  assert.equal(d.balance, 900);
  const ok = S.debtStatus(sch, [{ amount: 1300 }], '2026-04-20');
  assert.equal(ok.status, 'yopilgan'); assert.equal(ok.overdue, 0);
  const onTime = S.debtStatus(sch, [{ amount: 400 }], '2026-01-20');
  assert.equal(onTime.status, 'o\'z vaqtida'); assert.equal(onTime.next.due, '2026-02-10');
});

test('zaxira va moliya xulosasi', () => {
  const inv = S.inventory([
    { area: 50.5, status: 'sotilgan' }, { area: 70.25, status: 'bo\'sh' }, { area: 40, status: 'sotilgan' },
  ]);
  assert.equal(inv.total.n, 3); assert.equal(inv.total.m2, 160.75); assert.equal(inv.sotilgan.m2, 90.5);
  const l = S.ledger([
    { kind: 'kirim', category: 'Mijozlardan', amount: 1000.1 },
    { kind: 'chiqim', category: 'Material', amount: 400.05 },
    { kind: 'chiqim', category: 'Material', amount: 99.95 },
  ]);
  assert.equal(l.net, 500.1); assert.equal(l.cats[0].category, 'Mijozlardan');
  assert.equal(l.cats.find((c) => c.category === 'Material').amount, 500);
  assert.throws(() => S.ledger([{ kind: 'x', category: 'a', amount: 1 }]));
});

test('smeta: reja va fakt farqi', () => {
  const v = S.budgetVariance([{ item: 'Beton', plan: 1000, fact: 1150 }, { item: 'Armatura', plan: 0, fact: 10 }]);
  assert.equal(v[0].diff, 150); assert.equal(v[0].pct, 15); assert.equal(v[1].pct, null);
});
