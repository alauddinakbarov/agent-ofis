# Archivision prototipi

Chizma → strukturali JSON → 3D (GLB) → Geometry Lock → diagrammalar → interaktiv sayt.

```
pip install trimesh shapely numpy scipy networkx mapbox-earcut manifold3d cairosvg
python3 pipeline/run.py data/sample_house.json web/public/project
cd web && npm i && npm run build   # dist/ — statik sayt
```

- `data/*.json` — bino: qavatlar (kontur, balandlik), xonalar, teshiklar (devor raqami, offset, en, sill, balandlik), tom. Birlik: metr.
- `pipeline/geometry.py` — JSON → toifalangan meshlar (devor, yopma, oyna, rom, parapet).
- `pipeline/verify.py` — Geometry Lock: modelni qayta o'lchab chizma bilan solishtiradi, taxminlarni alohida chiqaradi.
- `pipeline/diagrams.py` — aksonometriya (SVG), reja, kesim, fasad (har deraza alohida yopiq kontur), bosh reja.
- `web/` — React + Tailwind + Lucide + motion/react + three.js. Split-pane, masonry natijalar, 3D ko'ruvchi.
- `pipeline/animate.py` — 9 bosqichli massing animatsiya, 1080×1920 MP4 (~31 s), o'zi yaratgan ovoz fonida (litsenziyasiz musiqa ishlatilmagan).
- Renderlar: Blender Cycles (Mac), `web/public/project/render_*.jpg`.

`data/sample_house.json` — NAMUNA, real chizma emas.
