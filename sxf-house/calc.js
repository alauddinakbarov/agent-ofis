/* SXF House — hisob-kitob yadrosi (prototip).
 * Sof funksiyalar: narx, bo'lib to'lash jadvali, to'lovlarni taqsimlash,
 * qarzdorlik (aging), kvartiralar zaxirasi va moliya xulosasi.
 * Pul tiyin/sentda butun son sifatida hisoblanadi (floating xatosiz).
 * Node (require) va brauzerda (window.SXF) ishlaydi.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.SXF = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const toCents = (v) => Math.round(Number(v) * 100);
  const fromCents = (c) => c / 100;

  // 'YYYY-MM-DD' -> {y,m,d} (UTC'siz, mahalliy sana sifatida)
  function parseDate(s) {
    const [y, m, d] = String(s).split('-').map(Number);
    if (!y || !m || !d) throw new Error('Sana noto\'g\'ri: ' + s);
    return { y, m, d };
  }
  const pad = (n) => String(n).padStart(2, '0');
  const fmtDate = ({ y, m, d }) => `${y}-${pad(m)}-${pad(d)}`;
  const daysInMonth = (y, m) => new Date(Date.UTC(y, m, 0)).getUTCDate();

  // Oy qo'shish: 31-yanvar + 1 oy = 28/29-fevral (oy oxiriga qisiladi)
  function addMonths(dateStr, n) {
    const { y, m, d } = parseDate(dateStr);
    const idx = y * 12 + (m - 1) + n;
    const ny = Math.floor(idx / 12), nm = (idx % 12) + 1;
    return fmtDate({ y: ny, m: nm, d: Math.min(d, daysInMonth(ny, nm)) });
  }

  function daysBetween(a, b) {
    const A = parseDate(a), B = parseDate(b);
    return Math.round((Date.UTC(B.y, B.m - 1, B.d) - Date.UTC(A.y, A.m - 1, A.d)) / 86400000);
  }

  /** Kvartira narxi: maydon × $/m², chegirma foizi bilan. */
  function unitPrice({ area, pricePerM2, discountPct = 0 }) {
    if (!(area > 0) || !(pricePerM2 > 0)) throw new Error('Maydon va narx musbat bo\'lishi kerak');
    if (discountPct < 0 || discountPct >= 100) throw new Error('Chegirma 0–99% oralig\'ida');
    const base = Math.round(area * 100) * Math.round(pricePerM2 * 100) / 100; // sent
    return fromCents(Math.round(base * (100 - discountPct) / 100));
  }

  /**
   * Bo'lib to'lash jadvali.
   * total — shartnoma summasi; down — boshlang'ich to'lov (summa) yoki downPct (%);
   * months — oylar soni (0 = to'liq to'lov); start — shartnoma sanasi;
   * firstDueOffset — birinchi oylik to'lov necha oydan keyin (odatda 1).
   * Yaxlitlash qoldig'i oxirgi to'lovga qo'shiladi: jadval yig'indisi = total.
   */
  function buildSchedule({ total, down, downPct, months, start, firstDueOffset = 1, roundTo = 1 }) {
    const T = toCents(total);
    if (!(T > 0)) throw new Error('Summa musbat bo\'lishi kerak');
    let D = down != null ? toCents(down) : Math.round(T * (downPct || 0) / 100);
    if (D < 0 || D > T) throw new Error('Boshlang\'ich to\'lov 0 va summa oralig\'ida bo\'lishi kerak');
    if (!Number.isInteger(months) || months < 0) throw new Error('Oylar soni butun va manfiy emas');
    if (months === 0 && D !== T) D = T; // muddatsiz — to'liq to'lov
    const rows = [];
    if (D > 0) rows.push({ no: 0, type: 'boshlang\'ich', due: start, amount: fromCents(D) });
    const rest = T - D;
    if (months > 0 && rest > 0) {
      const step = toCents(roundTo);
      const each = Math.floor(rest / months / step) * step;
      for (let i = 1; i <= months; i++) {
        const amt = i === months ? rest - each * (months - 1) : each;
        rows.push({ no: i, type: 'oylik', due: addMonths(start, firstDueOffset + i - 1), amount: fromCents(amt) });
      }
    }
    return rows;
  }

  /** To'lovlarni jadvalga FIFO tartibida taqsimlaydi (eng eski muddatdan). */
  function allocate(schedule, payments) {
    let pool = payments.reduce((s, p) => s + toCents(p.amount), 0);
    const out = schedule.map((r) => {
      const a = toCents(r.amount), paid = Math.min(a, pool);
      pool -= paid;
      return { ...r, paid: fromCents(paid), remaining: fromCents(a - paid) };
    });
    return { rows: out, overpaid: fromCents(pool) };
  }

  /** Qarzdorlik holati: asOf sanasiga muddati o'tgan qoldiq va aging guruhlari. */
  function debtStatus(schedule, payments, asOf) {
    const { rows, overpaid } = allocate(schedule, payments);
    const buckets = { '1-30': 0, '31-60': 0, '61-90': 0, '90+': 0 };
    let overdue = 0, notDue = 0, maxDays = 0;
    for (const r of rows) {
      const rem = toCents(r.remaining);
      if (!rem) continue;
      const late = daysBetween(r.due, asOf);
      if (late > 0) {
        overdue += rem; maxDays = Math.max(maxDays, late);
        const k = late <= 30 ? '1-30' : late <= 60 ? '31-60' : late <= 90 ? '61-90' : '90+';
        buckets[k] += rem;
      } else notDue += rem;
    }
    const total = rows.reduce((s, r) => s + toCents(r.amount), 0);
    const paid = rows.reduce((s, r) => s + toCents(r.paid), 0);
    for (const k in buckets) buckets[k] = fromCents(buckets[k]);
    const next = rows.find((r) => r.remaining > 0 && daysBetween(r.due, asOf) <= 0) || null;
    return {
      total: fromCents(total), paid: fromCents(paid), overpaid,
      balance: fromCents(total - paid), overdue: fromCents(overdue), notDue: fromCents(notDue),
      maxDaysLate: maxDays, buckets, next,
      status: overdue > 0 ? (maxDays > 30 ? 'jiddiy qarz' : 'kechikkan') : total === paid ? 'yopilgan' : 'o\'z vaqtida',
      rows,
    };
  }

  /** Kvartiralar zaxirasi: holat bo'yicha soni va m². */
  function inventory(units) {
    const s = { total: { n: 0, m2: 0 } };
    for (const u of units) {
      s.total.n++; s.total.m2 += toCents(u.area);
      s[u.status] = s[u.status] || { n: 0, m2: 0 };
      s[u.status].n++; s[u.status].m2 += toCents(u.area);
    }
    for (const k in s) s[k].m2 = fromCents(s[k].m2);
    return s;
  }

  /** Moliya: kirim/chiqim kategoriyalar bo'yicha va sof natija. */
  function ledger(entries) {
    const by = {}; let inc = 0, exp = 0;
    for (const e of entries) {
      const c = toCents(e.amount);
      if (e.kind === 'kirim') inc += c; else if (e.kind === 'chiqim') exp += c;
      else throw new Error('kind kirim yoki chiqim bo\'lishi kerak');
      const k = e.kind + ':' + e.category;
      by[k] = (by[k] || 0) + c;
    }
    const cats = Object.entries(by).map(([k, v]) => {
      const [kind, category] = k.split(':');
      return { kind, category, amount: fromCents(v) };
    }).sort((a, b) => b.amount - a.amount);
    return { income: fromCents(inc), expense: fromCents(exp), net: fromCents(inc - exp), cats };
  }

  /** Smeta: reja va fakt xarajatini taqqoslash. */
  function budgetVariance(lines) {
    return lines.map((l) => {
      const plan = toCents(l.plan), fact = toCents(l.fact);
      return { ...l, diff: fromCents(fact - plan), pct: plan ? Math.round((fact - plan) * 1000 / plan) / 10 : null };
    });
  }

  return { unitPrice, buildSchedule, allocate, debtStatus, inventory, ledger, budgetVariance, addMonths, daysBetween };
});
