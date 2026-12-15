# Automation Lab — holat

| Sana | run_id | Holat | Izoh |
|---|---|---|---|
| 2026-12-15 | init | done | Workspace yaratildi (bootstrap) |
| 2026-12-15 | skill-v1 | done | Skill `automation-lab-engineer` yaratildi: validator PASS, tests/run_tests.sh PASS |
| 2026-12-15 | lab-20261215-prod-fixes | done (3/4) | Ega ruxsati bilan: Errors yoqildi+sinaldi, Temur chati login bilan yopildi, RAG Gemini/brand_v2 ga o'tkazildi. Token: egasi qadami kerak |
| 2026-12-15 | lab-20261215-integration-audit | done | Audit (faqat o'qish): `../PROJECT_INTEGRATION_REPORT.md`, `../SKILL_REGISTRY.json`, `PROFILE_REGISTRY.json`. run_all ALL PASS; mac_job.py lint testi PASS |

## Joriy holat (2026-12-15)
| Element | Holat |
|---|---|
| Mac navbat API + worker | ✅ ishlaydi, ⚠️ token hali ochiq (egasi: Header Auth credential + Mac yozish ruxsati), recovery yo'q |
| Errors workflow | ✅ yoqildi (v 6ba73054), 27 workflow ulandi, sinov: exec 3576→3577 Telegram |
| Guardrails | ❌ publish qilinmagan |
| RAG Load documents | 🟡 tuzatildi va nashr (v 5b380d1f): Gemini embeddings, brand_v2; to'liq sinov Drive'ga fayl tushganda |
| Temur chati | ✅ faqat n8n login (live 3ea3760b); qoralama fd5c1462 ham tuzatildi, nashr qilinmagan |
| Claude Project → Mac (holding_run.py) | ✅ #142 |
| holding_topshiriqlar dispetcheri | ❌ yo'q |
| OmniBridge | ◻️ topilmadi |
