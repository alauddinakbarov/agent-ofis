// UZ / RU dictionaries. Data from the pipeline (room names, check details) stays as produced.
export const DICT = {
  uz: {
    tagline: 'Archivision · chizmadan saytgacha', loading: 'Yuklanmoqda…', sample: 'Namuna: real chizma emas',
    source: 'Manba', pipeline: 'Ishlab chiqarish ketma-ketligi', lockNote: "Model chizma ma'lumoti bilan qayta o'lchab solishtirildi (tolerans 2 sm).",
    mismatch: 'ta mos kelmaslik', less: 'Qisqartirish', all: 'Hammasi', assumptions: 'Taxminlar', areas: 'Maydonlar', gross: 'm² umumiy',
    terrace: 'Terrasa', results: 'Natijalar', glb: 'GLB yuklab olish', diagram: 'diagramma', viz: 'vizualizatsiya', download: 'Yuklab olish', close: 'Yopish',
    anim: 'Massa evolyutsiyasi', animNote: "Bitta izometrik model 9 bosqichda. Raqamlar chizma ma'lumotidan hisoblangan.",
    play: "Ijro", pause: "To'xtatish", soundOn: 'Ovoz yoqilgan', soundOff: "Ovoz o'chiq", mp4: 'MP4 yuklab olish',
    layers: { ground: 'Yer', roof: 'Tom', level: '-qavat' }, explode: 'Ajratish', loading3d: '3D model yuklanmoqda…', resetCam: 'Kamerani qaytarish',
    steps: ['Manba qabul qilindi', "Geometriya, masshtab, o'lchamlar", 'Strukturali JSON', '3D model', 'Asl chizma bilan solishtirish', 'Materiallar va yoritish', 'Professional render', 'Diagrammalar', 'Eksport', 'Interaktiv sayt', 'Yakuniy sifat nazorati'],
    res: { birdseye: 'Qush parvozi', render: 'Blender render', program: 'Funksional diagramma', exploded: 'Ajratilgan aksonometriya', context: 'Shahar konteksti', section: 'Kesim A-A', floor: 'Qavatlar tahlili', massing: 'Massa evolyutsiyasi 3×3', elevation: 'Old fasad (vektor)' },
    stages: ['Uchastka', 'Asos massasi', 'Vertikal ekstruziya', 'Massa artikulyatsiyasi', "Bo'shliq o'yish", 'Tom kompozitsiyasi', 'Funksional tashkil', 'Fasad va material', 'Yakuniy loyiha'],
  },
  ru: {
    tagline: 'Archivision · от чертежа до сайта', loading: 'Загрузка…', sample: 'Образец: не реальный чертёж',
    source: 'Источник', pipeline: 'Производственная цепочка', lockNote: 'Модель повторно измерена и сверена с данными чертежа (допуск 2 см).',
    mismatch: 'несоответствий', less: 'Свернуть', all: 'Все', assumptions: 'Допущения', areas: 'Площади', gross: 'м² общая',
    terrace: 'Терраса', results: 'Результаты', glb: 'Скачать GLB', diagram: 'диаграмма', viz: 'визуализация', download: 'Скачать', close: 'Закрыть',
    anim: 'Эволюция массы', animNote: 'Одна изометрическая модель в 9 этапах. Цифры рассчитаны по данным чертежа.',
    play: 'Пуск', pause: 'Пауза', soundOn: 'Звук включён', soundOff: 'Звук выключен', mp4: 'Скачать MP4',
    layers: { ground: 'Земля', roof: 'Кровля', level: '-й этаж' }, explode: 'Разнести', loading3d: 'Загрузка 3D-модели…', resetCam: 'Сбросить камеру',
    steps: ['Источник получен', 'Геометрия, масштаб, размеры', 'Структурированный JSON', '3D-модель', 'Сверка с оригиналом', 'Материалы и освещение', 'Профессиональный рендер', 'Диаграммы', 'Экспорт', 'Интерактивный сайт', 'Финальный контроль качества'],
    res: { birdseye: 'Вид с высоты', render: 'Рендер Blender', program: 'Функциональная диаграмма', exploded: 'Разнесённая аксонометрия', context: 'Городской контекст', section: 'Разрез А-А', floor: 'Анализ этажей', massing: 'Эволюция массы 3×3', elevation: 'Главный фасад (вектор)' },
    stages: ['Участок', 'Базовый объём', 'Вертикальная экструзия', 'Артикуляция массы', 'Вырезание пустот', 'Композиция кровли', 'Функциональная организация', 'Фасад и материал', 'Итоговый проект'],
  },
}
