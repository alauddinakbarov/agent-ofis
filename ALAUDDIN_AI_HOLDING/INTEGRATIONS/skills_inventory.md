# Skill inventari — 2026-12-15 (bulut sessiyasiga sinxronlangan)

Manba: claude.ai'dagi sinxron skill'lar (67 ta) + Mac probe'lari (2026-12-15, mac_navbat orqali). Desktop papkasini o'qib bo'lmadi (macOS PermissionError).

## Alauddinning o'z skill'lari (holding skill'lari ularga tayanadi)

| Skill | Tavsif | Qaysi holding skill'i ishlatadi |
|---|---|---|
| temur-buyruq | Use when Aladdin gives Temur (Agent Ofis CEO) any new project or task in the Claude app: ask up to 10 multiple… | temur-holding-ceo |
| agent-ofis | Run the user's 25-agent virtual company 'Agent Ofis' with Uzbek-named roles (Temur, Dilshod, Laylo...). Use wh… | temur-holding-ceo |
| agent-ofis-n8n-boshqaruv | Use when a task should run through Alauddin's n8n Agent Ofis: sending a brief to Temur, generating reference-b… | automation-lab-engineer, temur |
| bir-martada-tushunish | Use when Alauddin gives a task with a reference (video, reel, screenshot, site, photo) or says 'xuddi shunaqa'… | temur-holding-ceo |
| mcp-ornatuvchi | Use when Alauddin asks to set up, install or connect MCP servers (Revit, Rhino, Archicad, AutoCAD, Blender, Ad… | automation-lab-engineer, temur |
| bu-nimadan-yasalgan-video | Use when making a \Bu nimadan yasalgan?\ short: an Uzbek, phrase-by-phrase animated tech explainer (3D teardow… | bu-nimadan-yasalgan-production |
| pc-video-fon-tizimi | Use when making any Blender PC-build tutorial scene: the per-step living background system (black base, tinted… | bu-nimadan-yasalgan-production |
| sochniy-video-darajasi | Use when making or upgrading any explainer reel (Bu nimadan yasalgan, Nega shunday): the detail-density checkl… | bny, nega-shunday |
| nega-shunday-reels-qoidalari | Use when making any 'Nega shunday?' physics Reels (script, frame list, 2D/3D scenes, render, posting): Alauddi… | nega-shunday-physics |
| hasan-aka-ukalar-video-qoidalari | Use when making any 'Hasan va aka-ukalar' kids' episode (script, song, shots, montage, posting): Alauddin's st… | hasan-aka-ukalar-studio |
| chizmadan-renderga | Use for architecture visualisation from drawings: floor-plan PDFs to an accurate Blender model, real surroundi… | ai-architecture-studio, sxf |
| sayt-dizayn-didi | Use when building, restyling or reviewing a landing or company site so it does not look templated or 'AI-made'… | sxf-house-studio |
| scroll-tur-sayt | Use when building a reel-style real-estate or product site: full-screen scroll tour of photoreal stills, floor… | sxf-house-studio |

## Sotib olingan / tashqi skill paketlari (sinxronlangan)

ai-video-director, anatomy, anima, animate, auto-editor, auto-editor-export, auto-editor-transcribe, banner-design, brand, cold-script, davinci-resolve-editor, design-system, diagram-design, everygen-video, factory, famous-ig-carousel, find-skills, grilling, handoff, humanizer, hyperframes, hyperframes-cli, impeccable, instagram-content-growth, machine, manim-video, media-use, remotion-best-practices, remotion-captions, remotion-create, remotion-render, research, reverse-any-video, seecode, teach, teardown, to-questionnaire, ui-styling, ui-ux-pro-max, video-use, wait-what, web-motion-design-kit, 

Plagin to'plamlari: social-media-skills (~100), zizi-skills, superpowers, small-business, marketing, engineering, productivity, code-modernization, unity, unreal-engine, frontend-design.

✅ Keyframes Full Visual topildi: Mac `~/AgentOfis/keyframes` (v0.2.14, full-visual 0.2.2). Ichida AGENTS.md/CLAUDE.md, SETUP.md, 80 ta `scripts/*.mjs`, `.agents/skills/full-visual`. Doctor (8-dek): hammasi ok, faqat ElevenLabs ovoz kaliti yo'q. Asosiy qoida: har tasvir kodda chizilgan yoki real footage, AI generatsiya emas; bitta tasdiq (Full Visual uchun transkript), keyin butun video bir yo'la.

## Mac'dagi skill papkalari (probe v1/v2)
- `~/.claude/skills`: faqat `synced` (claude.ai sinxroni). Holding skill'lari `install_shared_skills.sh` bilan ulanadi.
- `~/.agents/skills` (Cursor agentlari): agent-sdk-create-agent, automate, autopilot, canvas, create-hook, create-rule, create-skill, create-subagent, deploy-with-vercel, goal, loop, migrate-to-skills, new-repo, onboard, origin, rename-chat, review, review-bugbot, review-security, sdk, share, shell, split-to-prs, statusline, update-cli-config, update-cursor-settings, visualize.
- Claude Desktop MCP: blender, excel, freecad.

## Qo'shilgan tashqi skill: archivision-studio (2026-12-15, egasi yukladi)
- Joyi: `03_AI_ARCHITECTURE/.claude/skills/archivision-studio/` (asl nusxa o'zgartirilmagan, `cp -n`). Bulut sessiyasida `~/.claude/skills/` ga ham nusxa (vaqtinchalik).
- Tarkibi: SKILL.md, README.md, references/workflows.md (14 rejim), references/visual-direction.md. Skript yo'q, API kalit yo'q.
- Tekshiruv: fayllar to'liq o'qildi; frontmatter va havolalar PASS; xavfli ko'rsatma topilmadi. Tashqi xizmatlar (hexa3d.io, meshy.ai, Gemini) faqat narx tasdig'i bilan.
- Bog'langan: `ai-architecture-studio`, `sxf-house-studio`. Holding 12-bo'lim standartiga yozilmagan — tashqi skill sifatida `SHARED_SKILLS/external_skills.txt` da.
- Mac'ga o'rnatish: `cp -Rn` (README bo'yicha). Eslatma: u tilga olgan `arch-diagram-animation` skill'i va Bruce Block kitobi PDF'i paketga kirmagan.

## Tashqi video/motion skill'lar (Mac `~/.claude/skills`, 2026-12-15)
Manba: egasi yuborgan Instagram ro'yxati. Jarayon: karantin klon (`~/AgentOfis/skills_inbox`, job #152) → kod tekshiruvi (zararli naqsh yo'q) → nusxalash (#155). 33/33 SKILL.md joyida, CLASH 0.
| Repo (commit) | Skill'lar |
|---|---|
| kajisho5/ffmpeg-skill (041d3f3) | ffmpeg-skill — 47 skript, `probe.py --help` ✅ (holding_venv Python 3.12) |
| kurbaitaev/ghost-editor (3f0fd7d) | ghost-editor (zernio-publish nashr skill'i yuklanmaydi) |
| agricidaniel/claude-shorts (a369fad) | claude-shorts |
| mattypark/Motion-graphics-skill (5db5896) | motion-video-director |
| cloudai-x/threejs-skills (0e18186) | threejs-* (13 ta) |
| iart-ai/motion-skills (eaa7341) | animated-infographic, animation-principles, chart-animation, explainer-video, javascript-animation, lower-thirds, motion-art-direction, remotion-video, repo-launch-video, talking-head-b-roll |
| Barty-Bart/motion-graphics (3d83d98) | explainer-default, explainer-engaging, explainer-high-energy, motion-broll, object-separation, sound-effects |
Vosita: yt-dlp 2026.12.12 (`~/.local/bin/yt-dlp`, uv tool; worker PATH'ida yo'q — to'liq yo'l bilan).
O'rnatilmagan: MotionClone (tadqiqot modeli, skill emas), awesome-claude-video-skills (faqat katalog), ychol-kr/claude-ffmpeg-skill va impertio-studio/threejs-claude-skill-package (klon rc 128 — nom xato yoki yopiq).
Kalit talab qiladigan qadamlar (Gemini, ElevenLabs, Pexels, Freesound, Firecrawl): kalit yo'q; pullik qism faqat egasi ruxsati bilan.
