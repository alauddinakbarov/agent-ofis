# SHARED_TOOLS
Umumiy vositalar alohida o'rnatilmaydi — har biri bitta joyda (single source of truth):
- `../01_AUTOMATION_LAB/scripts/bootstrap_workspace.py` — workspace strukturasi (idempotent)
- `../01_AUTOMATION_LAB/scripts/check_stack.py` — vositalar inventari
- `../01_AUTOMATION_LAB/tests/run_all.sh` — holding bo'yicha barcha testlar
- `../00_TEMUR/scripts/temur.py` — topshiriq/run boshqaruvi
- `../SHARED_SKILLS/quality-control/scripts/qc_check.py`, `validate_skill.py` — sifat nazorati
Bulutda Blender: `python3 -m venv /opt/bpyenv && /opt/bpyenv/bin/pip install bpy==5.3.1` (Python 3.13 kerak).
