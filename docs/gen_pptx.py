"""
Генератор .pptx презентации для защиты Кейса 3.
12 слайдов, тёмная тема в стиле MVP (#0f1115 + #6366f1).
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Cm, Inches, Pt


HERE = Path(__file__).resolve().parent
DST = HERE / "presentation.pptx"

# палитра (синхронно с frontend/style.css)
BG = RGBColor(0x0F, 0x11, 0x15)
CARD = RGBColor(0x18, 0x1B, 0x22)
BORDER = RGBColor(0x26, 0x2A, 0x33)
TEXT = RGBColor(0xE6, 0xE8, 0xEF)
MUTED = RGBColor(0x8B, 0x91, 0xA3)
ACCENT = RGBColor(0x63, 0x66, 0xF1)
POS = RGBColor(0x4A, 0xDE, 0x80)
NEG = RGBColor(0xF8, 0x71, 0x71)
NEU = RGBColor(0x94, 0xA3, 0xB8)


def set_bg(slide, color):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color


def add_text(slide, left, top, width, height, text, *,
             size=18, bold=False, color=TEXT, align=PP_ALIGN.LEFT,
             font="Calibri"):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Cm(0)
    tf.margin_right = Cm(0)
    tf.margin_top = Cm(0)
    tf.margin_bottom = Cm(0)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        r = p.add_run()
        r.text = line
        r.font.name = font
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return tb


def add_rect(slide, left, top, width, height, fill=CARD, line=BORDER):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shp.adjustments[0] = 0.05
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = line
    shp.line.width = Pt(0.75)
    shp.shadow.inherit = False
    if shp.has_text_frame:
        shp.text_frame.text = ""
    return shp


def add_chip(slide, left, top, width, height, text, color):
    """маленький бейдж с цветной заливкой и белым текстом"""
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shp.adjustments[0] = 0.4
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    shp.line.fill.background()
    tf = shp.text_frame
    tf.margin_left = Cm(0.2); tf.margin_right = Cm(0.2)
    tf.margin_top = Cm(0); tf.margin_bottom = Cm(0)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = RGBColor(0x0F, 0x11, 0x15)
    return shp


def slide_header(slide, num, total, title, subtitle=None):
    """единая шапка: счётчик слайдов справа сверху + заголовок"""
    # accent-полоска слева
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(0), Cm(0), Cm(0.3), Cm(19.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()

    add_text(slide, Cm(1.2), Cm(0.6), Cm(20), Cm(1.2),
             title, size=28, bold=True, color=TEXT)
    if subtitle:
        add_text(slide, Cm(1.2), Cm(1.9), Cm(20), Cm(0.8),
                 subtitle, size=14, color=MUTED)
    # счётчик
    add_text(slide, Cm(28), Cm(0.6), Cm(5), Cm(0.6),
             f"{num} / {total}", size=11, color=MUTED, align=PP_ALIGN.RIGHT)


# ─── СЛАЙДЫ ────────────────────────────────────────────────────────────────

TOTAL = 12


def build():
    prs = Presentation()
    prs.slide_width = Cm(33.867)   # 16:9 wide
    prs.slide_height = Cm(19.05)
    blank = prs.slide_layouts[6]

    # ──────── 1. ТИТУЛ ────────
    s = prs.slides.add_slide(blank)
    set_bg(s, BG)
    # тонкая полоса сверху
    line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(0), Cm(0), Cm(33.87), Cm(0.25))
    line.fill.solid(); line.fill.fore_color.rgb = ACCENT; line.line.fill.background()
    add_text(s, Cm(2), Cm(1.5), Cm(30), Cm(1),
             "УрФУ · ИРИТ-РТФ · 09.04.01 Инженерия машинного обучения",
             size=14, color=MUTED, align=PP_ALIGN.CENTER)
    add_text(s, Cm(2), Cm(5.5), Cm(30), Cm(2.5),
             "Дневник настроений",
             size=60, bold=True, color=TEXT, align=PP_ALIGN.CENTER)
    add_text(s, Cm(2), Cm(8.5), Cm(30), Cm(1.5),
             "Веб-сервис с автоматическим ML-анализом тональности записей",
             size=20, color=MUTED, align=PP_ALIGN.CENTER)
    # бейдж "Кейс 3"
    chip = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                              Cm(14.93), Cm(11), Cm(4), Cm(1.1))
    chip.adjustments[0] = 0.4
    chip.fill.solid(); chip.fill.fore_color.rgb = ACCENT; chip.line.fill.background()
    tf = chip.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "КЕЙС 3"
    r.font.name = "Calibri"; r.font.size = Pt(16); r.font.bold = True
    r.font.color.rgb = RGBColor(0x0F, 0x11, 0x15)

    add_text(s, Cm(2), Cm(15.5), Cm(30), Cm(0.8),
             "Видякин Николай",
             size=18, bold=True, color=TEXT, align=PP_ALIGN.CENTER)
    add_text(s, Cm(2), Cm(16.5), Cm(30), Cm(0.8),
             "Руководитель: ______________",
             size=14, color=MUTED, align=PP_ALIGN.CENTER)
    add_text(s, Cm(2), Cm(17.5), Cm(30), Cm(0.8),
             "Екатеринбург · 2026",
             size=12, color=MUTED, align=PP_ALIGN.CENTER)

    # ──────── 2. ПРОБЛЕМА ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 2, TOTAL, "Проблема", "Почему mood-tracker и почему сейчас")

    # 3 карточки-цифры
    cards = [
        ("1 млрд", "людей в мире с нарушениями\nпсихического здоровья", "ВОЗ, 2025"),
        ("Каждый 3-й", "россиянин с симптомами\nдепрессии и тревоги", "РАН"),
        ("×4", "рост продаж противотревожных\nв РФ с 2019 по 2025", "DSM Group"),
    ]
    for i, (big, mid, src) in enumerate(cards):
        x = Cm(1.5 + i * 10.5)
        add_rect(s, x, Cm(3.5), Cm(9.5), Cm(5.5))
        add_text(s, x, Cm(4), Cm(9.5), Cm(1.8), big, size=44, bold=True,
                 color=ACCENT, align=PP_ALIGN.CENTER)
        add_text(s, x, Cm(6.4), Cm(9.5), Cm(2), mid, size=14, color=TEXT,
                 align=PP_ALIGN.CENTER)
        add_text(s, x, Cm(8.3), Cm(9.5), Cm(0.6), src, size=10, color=MUTED,
                 align=PP_ALIGN.CENTER)

    # цитата
    add_rect(s, Cm(1.5), Cm(10.5), Cm(30.5), Cm(5), fill=CARD)
    add_text(s, Cm(2), Cm(11), Cm(29), Cm(1),
             "Студент сталкивается с эмоциональными колебаниями,",
             size=20, color=TEXT)
    add_text(s, Cm(2), Cm(12), Cm(29), Cm(1),
             "источник которых неочевиден — учёба? работа? сон?",
             size=20, color=TEXT)
    add_text(s, Cm(2), Cm(13.3), Cm(29), Cm(1),
             "Нужен простой инструмент, который сам разметит запись",
             size=20, color=TEXT)
    add_text(s, Cm(2), Cm(14.3), Cm(29), Cm(1),
             "и покажет, какие события системно роняют настроение.",
             size=20, color=TEXT)

    add_text(s, Cm(1.5), Cm(16.5), Cm(30), Cm(0.7),
             "Jobs-To-Be-Done: «нанять» дневник, чтобы переложить на него самоклассификацию эмоций",
             size=13, color=MUTED, align=PP_ALIGN.LEFT)

    # ──────── 3. РЫНОК ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 3, TOTAL, "Рынок", "Mental health apps растёт двузначными темпами")

    # большая цифра + CAGR
    add_rect(s, Cm(1.5), Cm(3.5), Cm(15.5), Cm(7.5))
    add_text(s, Cm(2), Cm(4), Cm(14.5), Cm(1), "Объём мирового рынка",
             size=14, color=MUTED)
    add_text(s, Cm(2), Cm(5.2), Cm(14.5), Cm(2.5), "$9,94 млрд",
             size=48, bold=True, color=TEXT)
    add_text(s, Cm(2), Cm(7.8), Cm(14.5), Cm(0.8), "2025 →  $22,73 млрд к 2030",
             size=20, color=ACCENT, bold=True)
    add_text(s, Cm(2), Cm(8.8), Cm(14.5), Cm(0.8), "CAGR 18,0%",
             size=16, color=POS)
    add_text(s, Cm(2), Cm(10), Cm(14.5), Cm(0.7),
             "MarketsandMarkets, 2025",
             size=11, color=MUTED)

    # правая колонка — буллеты
    add_rect(s, Cm(17.5), Cm(3.5), Cm(15), Cm(7.5))
    add_text(s, Cm(18), Cm(4), Cm(14), Cm(0.8), "Ключевые факты",
             size=14, bold=True, color=ACCENT)
    bullets = [
        "• 1 200+ активных mental health приложений",
        "• 54% фокусируются на anxiety / depression",
        "• 68% уже интегрируют AI-driven анализ",
        "• 41% рынка — Северная Америка",
    ]
    for i, b in enumerate(bullets):
        add_text(s, Cm(18), Cm(5.2 + i * 1.2), Cm(14), Cm(1), b,
                 size=15, color=TEXT)
    add_text(s, Cm(18), Cm(10.2), Cm(14), Cm(0.5),
             "Technavio · MarketsandMarkets, 2025",
             size=11, color=MUTED)

    # вывод снизу
    add_rect(s, Cm(1.5), Cm(12), Cm(31), Cm(5.5), fill=CARD)
    add_text(s, Cm(2), Cm(12.5), Cm(30), Cm(1), "Вывод",
             size=14, bold=True, color=ACCENT)
    add_text(s, Cm(2), Cm(13.6), Cm(30), Cm(1),
             "Ниша «ML mood-tracker» подтверждена.",
             size=22, bold=True, color=TEXT)
    add_text(s, Cm(2), Cm(15), Cm(30), Cm(2),
             "Рынок большой, растёт, и AI в нём уже норма — а вот реальной\n"
             "ML-классификации произвольного текста почти нет.",
             size=16, color=TEXT)

    # ──────── 4. КОНКУРЕНТЫ — ML-вакуум ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 4, TOTAL, "Конкуренты",
                 "ML-вакуум на массовом рынке mood-tracker'ов")

    headers = ["Приложение", "ML на тексте", "Свободный текст",
               "Open-source", "Локальные данные"]
    rows = [
        ("Daylio",       "Нет",       "Опционально", "Нет", "Нет"),
        ("Moodflow",     "Нет",       "Да",          "Нет", "Нет"),
        ("eMoods",       "Нет",       "Да",          "Нет", "Частично"),
        ("Notion DIY",   "Нет",       "Да",          "Нет", "Нет"),
        ("Mood Diary",   "Да (XLM-R)", "Да",         "Да",  "Да"),
    ]
    col_w = [Cm(7), Cm(6), Cm(6), Cm(5.5), Cm(6)]
    col_x = [Cm(1.5)]
    for w in col_w[:-1]:
        col_x.append(col_x[-1] + w)
    row_h = Cm(1.3)
    y0 = Cm(3.8)

    # заголовки
    for ci, (h, w) in enumerate(zip(headers, col_w)):
        add_rect(s, col_x[ci], y0, w, row_h, fill=CARD)
        add_text(s, col_x[ci], y0 + Cm(0.05), w, row_h, h,
                 size=12, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)

    # данные
    for ri, row in enumerate(rows):
        y = y0 + Cm(1.4) + Cm(ri * 1.5)
        is_us = ri == len(rows) - 1
        fill = RGBColor(0x1F, 0x23, 0x35) if is_us else CARD
        for ci, val in enumerate(row):
            add_rect(s, col_x[ci], y, col_w[ci], Cm(1.4), fill=fill)
            color = ACCENT if is_us and ci == 0 else TEXT
            bold = is_us
            add_text(s, col_x[ci], y + Cm(0.1), col_w[ci], Cm(1.2),
                     val, size=12, color=color, bold=bold,
                     align=PP_ALIGN.CENTER)

    add_text(s, Cm(1.5), Cm(16), Cm(31), Cm(1.5),
             "Никто из массовых решений не классифицирует свободный\n"
             "русскоязычный текст автоматически. Это наша точка дифференциации.",
             size=14, color=MUTED, align=PP_ALIGN.LEFT)

    # ──────── 5. ЦА + ГИПОТЕЗА ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 5, TOTAL, "Целевая аудитория и гипотезы",
                 "Кому делаем и какие гипотезы проверяем")

    # левая колонка — персона
    add_rect(s, Cm(1.5), Cm(3.5), Cm(15), Cm(13))
    add_text(s, Cm(2), Cm(4), Cm(14), Cm(0.7), "USER PERSONA",
             size=11, bold=True, color=ACCENT)
    add_text(s, Cm(2), Cm(5), Cm(14), Cm(1.2),
             "Анастасия, 20",
             size=28, bold=True, color=TEXT)
    add_text(s, Cm(2), Cm(7), Cm(14), Cm(0.8),
             "Студентка-бакалавр 3 курса",
             size=14, color=MUTED)
    add_text(s, Cm(2), Cm(8.3), Cm(14), Cm(0.8),
             "БОЛЬ:", size=11, bold=True, color=NEG)
    add_text(s, Cm(2), Cm(9), Cm(14), Cm(3),
             "Настроение скачет в сессию, но не понимает —\n"
             "учёба? режим сна? отношения? Заметки разбросаны,\n"
             "аналитики из них не извлечь.",
             size=13, color=TEXT)
    add_text(s, Cm(2), Cm(12.5), Cm(14), Cm(0.8),
             "ПОТРЕБНОСТЬ:", size=11, bold=True, color=POS)
    add_text(s, Cm(2), Cm(13.2), Cm(14), Cm(3),
             "Написала пару фраз — приложение само разметило\n"
             "и через месяц показало, что роняет настроение.",
             size=13, color=TEXT)

    # правая колонка — гипотезы
    add_rect(s, Cm(17.5), Cm(3.5), Cm(15), Cm(13))
    add_text(s, Cm(18), Cm(4), Cm(14), Cm(0.7), "ПРОДУКТОВЫЕ ГИПОТЕЗЫ",
             size=11, bold=True, color=ACCENT)

    add_text(s, Cm(18), Cm(5), Cm(14), Cm(0.8),
             "H1 — гипотеза ценности",
             size=15, bold=True, color=POS)
    add_text(s, Cm(18), Cm(6), Cm(14), Cm(3.5),
             "Если ML сам назначает класс эмоции по тексту —\n"
             "пользователю не надо классифицировать состояние\n"
             "вручную, и время на запись < 30 секунд.",
             size=13, color=TEXT)

    add_text(s, Cm(18), Cm(10), Cm(14), Cm(0.8),
             "H2 — гипотеза аналитики",
             size=15, bold=True, color=ACCENT)
    add_text(s, Cm(18), Cm(11), Cm(14), Cm(4.5),
             "После ~20 записей агрегат по тегам событий\n"
             "покажет статистически осмысленную картину:\n"
             "какие активности роняют, а какие поднимают\n"
             "настроение.",
             size=13, color=TEXT)
    add_text(s, Cm(18), Cm(15), Cm(14), Cm(0.8),
             "→ проверено эмпирически (см. слайд 10)",
             size=12, color=POS, bold=True)

    # ──────── 6. СТЕК ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 6, TOTAL, "Технологический стек",
                 "Что выбрано и почему")

    blocks = [
        ("BACKEND", [
            "FastAPI 0.136",
            "SQLAlchemy 2.0",
            "Pydantic 2.13",
            "SQLite (одним файлом)",
        ], "async, авто-OpenAPI, type-hints"),
        ("ML", [
            "HuggingFace transformers",
            "PyTorch 2.12 CPU-only",
            "XLM-RoBERTa-base",
            "278M параметров · 1.1 GB",
        ], "мультиязычная, zero-shot RU"),
        ("FRONTEND", [
            "Vanilla JS",
            "Chart.js 4.4 (vendored)",
            "Никаких сборщиков",
            "Single-origin с API",
        ], "минимум сложности, ноль зависимостей"),
        ("DEPLOY", [
            "Docker + compose",
            "Named volume для БД",
            "Модель прогревается",
            "в образ на этапе build",
        ], "docker compose up — одна команда"),
    ]
    # 4 колонки шириной 7.4 см, gap 0.4 см → размах 31.2 см от 1.3 до 32.5
    for i, (title, items, sub) in enumerate(blocks):
        x = Cm(1.3 + i * 7.85)
        add_rect(s, x, Cm(3.5), Cm(7.4), Cm(11.5))
        add_text(s, x, Cm(4), Cm(7.4), Cm(0.8), title,
                 size=13, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
        for j, it in enumerate(items):
            add_text(s, x + Cm(0.3), Cm(5.4 + j * 1.3), Cm(6.8), Cm(1.1),
                     "• " + it, size=12, color=TEXT)
        # подпись внизу карточки, ближе к буллетам
        add_text(s, x + Cm(0.3), Cm(11.2), Cm(6.8), Cm(2.5), sub,
                 size=11, color=MUTED, align=PP_ALIGN.CENTER)

    add_text(s, Cm(1.5), Cm(16), Cm(31), Cm(1),
             "Сознательные отказы: нет React, нет CDN, нет внешних API в рантайме, нет авторизации",
             size=12, color=MUTED, align=PP_ALIGN.CENTER)

    # ──────── 7. АРХИТЕКТУРА ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 7, TOTAL, "Архитектура",
                 "Single-origin SPA + REST + ML inline")

    layers = [
        ("Браузер пользователя", "index.html · app.js · Chart.js (vendored)", TEXT),
        ("FastAPI · uvicorn", "9 endpoints · Pydantic схемы · lifespan", ACCENT),
        ("ML layer", "HuggingFace pipeline (lazy load + Lock)", POS),
        ("Storage", "SQLAlchemy 2.0 · SQLite · named volume", NEU),
    ]
    for i, (lbl, sub, color) in enumerate(layers):
        y = Cm(4 + i * 3)
        add_rect(s, Cm(5), y, Cm(24), Cm(2.5))
        add_text(s, Cm(5.5), y + Cm(0.2), Cm(23), Cm(1), lbl,
                 size=18, bold=True, color=color)
        add_text(s, Cm(5.5), y + Cm(1.3), Cm(23), Cm(1), sub,
                 size=12, color=MUTED)
        # стрелка вниз
        if i < len(layers) - 1:
            arr = s.shapes.add_shape(MSO_SHAPE.DOWN_ARROW,
                                     Cm(16.5), y + Cm(2.6), Cm(1), Cm(0.4))
            arr.fill.solid(); arr.fill.fore_color.rgb = ACCENT
            arr.line.fill.background()

    add_text(s, Cm(1.5), Cm(16.5), Cm(31), Cm(0.8),
             "Frontend и API за одним origin — никаких CORS-проблем, lazy ML-инициализация, "
             "thread-safe singleton",
             size=11, color=MUTED, align=PP_ALIGN.CENTER)

    # ──────── 8. ФУНКЦИОНАЛ ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 8, TOTAL, "Реализованный функционал MVP",
                 "Что покрыто из требований кейса")

    # таблица "требование → реализация"
    rows = [
        ("Форма ввода (текст + эмодзи)", "POST /entries · 2000 симв · datalist тегов"),
        ("Визуализация", "4 чарта: line, doughnut, weekday bar, tags bar"),
        ("API анализа тональности", "ML-классификация при создании · 3 класса · score [-1..+1]"),
        ("Рекомендации", "Текстовые советы + Spotify-плейлисты на negative"),
        ("Связь с событиями ⭐", "Tag-система + /analytics/tags (avg по тегу)"),
        ("Комментарии (доп.)", "PATCH /entries/{id} с inline-редактированием"),
    ]
    for i, (req, impl) in enumerate(rows):
        y = Cm(3.8 + i * 2)
        add_rect(s, Cm(1.5), y, Cm(13), Cm(1.6), fill=CARD)
        add_text(s, Cm(2), y + Cm(0.3), Cm(12), Cm(1), req,
                 size=14, bold=True, color=TEXT)
        # галочка
        chip = s.shapes.add_shape(MSO_SHAPE.OVAL,
                                  Cm(14.7), y + Cm(0.3), Cm(1), Cm(1))
        chip.fill.solid(); chip.fill.fore_color.rgb = POS
        chip.line.fill.background()
        tf = chip.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = "✓"
        r.font.name = "Calibri"; r.font.size = Pt(16); r.font.bold = True
        r.font.color.rgb = BG

        add_rect(s, Cm(16), y, Cm(16.5), Cm(1.6), fill=CARD)
        add_text(s, Cm(16.5), y + Cm(0.3), Cm(16), Cm(1), impl,
                 size=12, color=MUTED)

    # ──────── 9. ДЕМО ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 9, TOTAL, "Демо",
                 "Скриншоты работающего приложения")

    # 4 квадранта для скриншотов
    coords = [
        (Cm(1.5), Cm(3.8), "Главная: форма ввода"),
        (Cm(17.5), Cm(3.8), "Сводка + распределение"),
        (Cm(1.5), Cm(10.5), "Графики (по дням / по тегам)"),
        (Cm(17.5), Cm(10.5), "История с цветной индикацией"),
    ]
    for x, y, lbl in coords:
        add_rect(s, x, y, Cm(15), Cm(6.2))
        add_text(s, x, y + Cm(2.5), Cm(15), Cm(1),
                 "[ВСТАВИТЬ СКРИНШОТ]",
                 size=16, color=MUTED, align=PP_ALIGN.CENTER, bold=True)
        add_text(s, x, y + Cm(4.5), Cm(15), Cm(0.8), lbl,
                 size=13, color=TEXT, align=PP_ALIGN.CENTER)

    # ──────── 10. РЕЗУЛЬТАТЫ ML ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 10, TOTAL, "Качество ML-классификации",
                 "20 размеченных вручную русскоязычных фраз, zero-shot")

    # 3 больших цифры
    metrics = [
        ("85,0%", "Accuracy", "17 / 20 верно", POS),
        ("22 мс", "Latency", "среднее на CPU", ACCENT),
        ("100%", "Recall (pos)", "7/7 positive\nпойманы", POS),
    ]
    for i, (big, lbl, sub, color) in enumerate(metrics):
        x = Cm(1.5 + i * 7.5)
        add_rect(s, x, Cm(3.8), Cm(7), Cm(6))
        add_text(s, x, Cm(4.3), Cm(7), Cm(2.5), big,
                 size=52, bold=True, color=color, align=PP_ALIGN.CENTER)
        add_text(s, x, Cm(7.2), Cm(7), Cm(1), lbl,
                 size=16, bold=True, color=TEXT, align=PP_ALIGN.CENTER)
        add_text(s, x, Cm(8.3), Cm(7), Cm(2), sub,
                 size=12, color=MUTED, align=PP_ALIGN.CENTER)

    # confusion matrix справа
    cm_x = Cm(24.5); cm_y = Cm(3.8)
    add_rect(s, cm_x, cm_y, Cm(8), Cm(6))
    add_text(s, cm_x, cm_y + Cm(0.3), Cm(8), Cm(0.8),
             "Confusion matrix",
             size=13, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    cm_data = [
        ["",     "pos", "neu", "neg"],
        ["pos",  "7",   "0",   "0"  ],
        ["neu",  "2",   "4",   "0"  ],
        ["neg",  "0",   "1",   "6"  ],
    ]
    cw = Cm(1.8); ch = Cm(1)
    for ri, row in enumerate(cm_data):
        for ci, val in enumerate(row):
            xx = cm_x + Cm(0.3) + cw * ci
            yy = cm_y + Cm(1.3) + ch * ri
            is_diag = ri > 0 and ci > 0 and ri == ci
            bg = POS if (is_diag and val != "0") else CARD
            color = BG if is_diag else TEXT
            if ri == 0 or ci == 0:
                bg = CARD; color = ACCENT
            shp = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, xx, yy, cw, ch)
            shp.fill.solid(); shp.fill.fore_color.rgb = bg
            shp.line.color.rgb = BORDER; shp.line.width = Pt(0.5)
            tf = shp.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = val
            r.font.name = "Calibri"; r.font.size = Pt(14)
            r.font.bold = (ri == 0 or ci == 0 or is_diag)
            r.font.color.rgb = color

    # внизу — интерпретация
    add_rect(s, Cm(1.5), Cm(10.5), Cm(31), Cm(6.5), fill=CARD)
    add_text(s, Cm(2), Cm(11), Cm(30), Cm(1), "Интерпретация",
             size=14, bold=True, color=ACCENT)
    interp = [
        "• Модель cardiffnlp/twitter-xlm-roberta-base-sentiment явно НЕ обучалась на русском",
        "• Русский поддерживается через базовую XLM-R (100+ языков) — zero-shot",
        "• 85% accuracy на дневниковом тексте без fine-tuning — рабочий результат",
        "• Нет грубых ошибок «pos → neg». Все промахи на одну градацию рядом",
        "• Модель слегка оптимистична: 2 нейтральных интерпретированы как positive",
    ]
    for i, b in enumerate(interp):
        add_text(s, Cm(2), Cm(12 + i * 0.9), Cm(30), Cm(1), b,
                 size=13, color=TEXT)

    # ──────── 11. СВЯЗЬ С СОБЫТИЯМИ ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 11, TOTAL,
                 "Связь настроения с событиями",
                 "Реализация пункта кейса «анализ изменений в настроении»")

    # горизонтальный барчарт нарисуем вручную из shapes
    tags = [
        ("друзья",   +0.86, POS,    1),
        ("спорт",    +0.84, POS,    2),
        ("хобби",    +0.54, POS,    3),
        ("учёба",    +0.23, POS,    6),
        ("семья",    +0.01, NEU,    3),
        ("работа",   -0.71, NEG,    2),
        ("сон",      -0.87, NEG,    1),
    ]
    # центр графика по X — это score=0
    base_x = Cm(15)  # ось нуля
    max_score = 1.0
    pixel_per_unit = Cm(9)  # 1.0 ≈ 9 см

    y0 = Cm(4)
    row_h = Cm(1.5)
    label_w = Cm(4)

    # ось нуля
    line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                              base_x - Cm(0.05), y0 - Cm(0.3),
                              Cm(0.1), row_h * len(tags) + Cm(0.5))
    line.fill.solid(); line.fill.fore_color.rgb = MUTED
    line.line.fill.background()

    for i, (name, sc, color, count) in enumerate(tags):
        y = y0 + i * row_h
        # лейбл слева
        add_text(s, base_x - label_w - Cm(0.3), y + Cm(0.2),
                 label_w, Cm(1), f"{name} ({count})",
                 size=13, bold=True, color=TEXT, align=PP_ALIGN.RIGHT)
        # бар
        bar_w = Cm(abs(sc) * pixel_per_unit.cm)
        bar_x = base_x if sc > 0 else base_x - bar_w
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE,
                                 bar_x, y, bar_w, Cm(1))
        bar.fill.solid(); bar.fill.fore_color.rgb = color
        bar.line.fill.background()
        # значение
        val_str = f"{sc:+.2f}"
        if sc > 0:
            add_text(s, bar_x + bar_w + Cm(0.2), y + Cm(0.2),
                     Cm(2), Cm(1), val_str,
                     size=12, color=color, bold=True)
        else:
            add_text(s, bar_x - Cm(2.2), y + Cm(0.2),
                     Cm(2), Cm(1), val_str,
                     size=12, color=color, bold=True, align=PP_ALIGN.RIGHT)

    add_text(s, Cm(1.5), Cm(15.5), Cm(31), Cm(1.2),
             "20 записей → агрегат /analytics/tags → инсайт:",
             size=14, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    add_text(s, Cm(1.5), Cm(16.5), Cm(31), Cm(0.8),
             "спорт и друзья поднимают, работа и нарушения сна — роняют",
             size=14, color=TEXT, align=PP_ALIGN.CENTER)

    # ──────── 12. ИТОГ + ROADMAP ────────
    s = prs.slides.add_slide(blank); set_bg(s, BG)
    slide_header(s, 12, TOTAL, "Итог и дорожная карта",
                 "Что готово сейчас и куда расти")

    # левая колонка — что сделано
    add_rect(s, Cm(1.5), Cm(3.5), Cm(15), Cm(13))
    add_text(s, Cm(2), Cm(4), Cm(14), Cm(0.8), "СДЕЛАНО",
             size=12, bold=True, color=POS)
    done = [
        "Все 3 обязательных + 3 доп. требования",
        "ML accuracy 85% / latency 22 мс",
        "Эмпирически подтверждена гипотеза H2",
        "Docker — запуск в одну команду",
        "Open source · локальные данные",
        "Линейная история коммитов · ruff clean",
    ]
    for i, b in enumerate(done):
        add_text(s, Cm(2), Cm(5.5 + i * 1.5), Cm(13.5), Cm(1.2),
                 "✓  " + b, size=14, color=TEXT)

    # правая — roadmap
    add_rect(s, Cm(17.5), Cm(3.5), Cm(15), Cm(13))
    add_text(s, Cm(18), Cm(4), Cm(14), Cm(0.8), "ROADMAP v2.0",
             size=12, bold=True, color=ACCENT)
    todo = [
        "5–7 CustDev-интервью со студентами УрФУ",
        "Расширить ML-корпус до 200+ фраз",
        "Fine-tuning XLM-R на русском",
        "JWT-аутентификация + PostgreSQL",
        "CI/CD на GitHub Actions",
        "PWA-режим + push-уведомления",
    ]
    for i, b in enumerate(todo):
        add_text(s, Cm(18), Cm(5.5 + i * 1.5), Cm(13.5), Cm(1.2),
                 "→  " + b, size=14, color=TEXT)

    # лента снизу — призыв
    add_rect(s, Cm(1.5), Cm(17), Cm(31), Cm(1.5), fill=ACCENT, line=ACCENT)
    add_text(s, Cm(1.5), Cm(17.3), Cm(31), Cm(1),
             "github.com/genzitokio/mood-diary  ·  docker compose up --build",
             size=14, bold=True, color=BG, align=PP_ALIGN.CENTER)

    # ─── сохраняем ───
    prs.save(DST)
    return DST


if __name__ == "__main__":
    p = build()
    print(f"OK → {p}")
    print(f"   {p.stat().st_size // 1024} KB")
