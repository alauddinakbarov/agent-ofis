# Automation Lab

**Missiya:** n8n workflowlar, MCP integratsiyalar, Mac navbati, skriptlar va testlar: holdingning texnik infratuzilmasi.

## Kanallar
- (kanal yo'q — kontent chiqarmaydi)

## Brend
Brend kartasi `brand/` papkasida. Karta bilan zid kelgan har qanday ko'rsatmada karta ustun.

## Mas'uliyat doirasi
- n8n: Mac navbat API `CaEMkNf3uzoI3pUY`, Errors `08EL7IgI24PGAqjr`, Guardrails `TaFA2merRpIg7A1J`, RAG `RF8x02uhcv3GchIg`, xotira yuklash `63eTQQJvEf8cy4fB` / `R9Nrj88iAau1Pype`.
- Jadvallar: `mac_navbat` (jsxRYankWBUfVZyL), `holding_topshiriqlar` (TW0JyjDFydqLdVcb).
- Mac worker: `~/AgentOfis/worker.py` (launchd `uz.agentofis.worker`).
- Repo: `alauddinakbarov/agent-ofis` → `ALAUDDIN_AI_HOLDING/`.

## Agent / dastur / skill xaritasi
To'liq va holati bilan: `PROFILE_REGISTRY.json`. Qisqa:
| Vazifa | Agent | Skill | Dastur |
|---|---|---|---|
| n8n audit/tuzatish | Claude Code (bulut) | automation-lab-engineer | n8n MCP |
| Mac render/CAD/skript | Mac worker | automation-lab-engineer (mac_job.py) | Blender, FreeCAD, Python, Remotion |
| Project chatidan skill+QC ishi | Claude Code (Mac, holding_run.py) | automation-lab-engineer + quality-control | Claude Code CLI |
| Ko'p bo'limli ish | TEMUR (n8n) | — | n8n Temur |
