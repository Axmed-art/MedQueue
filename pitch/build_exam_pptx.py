"""Build a clean, light, MedQueue-branded 10-slide exam deck without AI-style card clutter."""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
LOGO_PATH = ROOT / "MedQueue" / "assets" / "medqueue-logo.jpg"
OUT_PATH = Path(__file__).resolve().with_name("MedQueue_exam_final.pptx")

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

FONT = "Segoe UI"
FONT_MONO = "Consolas"

# MedQueue website palette (from MedQueue/assets/site.css & logo)
BG = RGBColor(0xFF, 0xFF, 0xFF)          # Clean white canvas
SOFT_BG = RGBColor(0xF4, 0xF8, 0xFD)     # Subtle ice tint for contrast bands
SOFT_BLUE = RGBColor(0xEA, 0xF3, 0xFE)   # Light blue highlight
NAVY = RGBColor(0x11, 0x1B, 0x35)        # MedQueue deep navy
INK = RGBColor(0x17, 0x23, 0x34)         # Body ink
MUTED = RGBColor(0x5C, 0x6B, 0x80)       # Muted slate
BLUE = RGBColor(0x16, 0x77, 0xD2)        # MedQueue primary blue
BLUE_BRIGHT = RGBColor(0x28, 0x79, 0xED) # Action blue
LINE = RGBColor(0xD8, 0xE3, 0xF0)        # Crisp hairline border
MINT = RGBColor(0x12, 0x6B, 0x43)        # Verified / money green
MINT_SOFT = RGBColor(0xEA, 0xF7, 0xF0)   # Soft mint tint
DROP_BORDER = RGBColor(0x94, 0xA3, 0xB8) # Dashed frame border
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def strip_shadow(shape):
    """Strip PowerPoint's default drop shadow so every element stays crisp and flat."""
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    for tag in list(spPr):
        if tag.tag.endswith("effectLst"):
            spPr.remove(tag)
    spPr.append(parse_xml('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))


def set_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def rect(slide, left, top, width, height, fill=None, border=None, border_pt=0.75, dashed=False):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    strip_shadow(shape)
    if fill is not None:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    else:
        shape.fill.background()
    if border is not None:
        shape.line.color.rgb = border
        shape.line.width = Pt(border_pt)
        if dashed:
            shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        shape.line.fill.background()
    return shape


def text(slide, left, top, width, height, content, size=14, color=INK, bold=False,
         font=FONT, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(1)
    tf.margin_bottom = Pt(1)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = content
    r.font.name = font
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return box


def bullets(slide, left, top, width, height, items, size=13, color=INK, accent=BLUE, space_after=10):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Pt(2)
    tf.margin_right = Pt(2)
    tf.margin_top = Pt(1)
    tf.margin_bottom = Pt(1)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.2
        r_mark = p.add_run()
        r_mark.text = "—  "
        r_mark.font.name = FONT
        r_mark.font.size = Pt(size)
        r_mark.font.bold = True
        r_mark.font.color.rgb = accent
        if isinstance(item, tuple):
            lead, rest = item
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = MUTED
        else:
            r1 = p.add_run()
            r1.text = item
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.color.rgb = color
    return box


def frame(slide, left, top, width, height, tag, title, hint, accent=BLUE):
    """Clean, flat rectangular placeholder frame for screenshots, receipts, and chats."""
    rect(slide, left, top, width, height, fill=SOFT_BG, border=DROP_BORDER, border_pt=1.0, dashed=True)
    # Minimal top accent strip (2pt)
    rect(slide, left, top, width, 0.04, fill=accent)
    text(slide, left + 0.16, top + 0.14, width - 0.32, 0.24, tag,
         size=9, color=accent, bold=True, font=FONT_MONO)
    lines = title.count("\n") + 1
    title_h = 0.34 if lines == 1 else 0.58
    cy = top + height / 2 - (title_h + 0.44) / 2
    text(slide, left + 0.2, cy, width - 0.4, title_h, title,
         size=13.5, color=NAVY, bold=True, align=PP_ALIGN.CENTER)
    text(slide, left + 0.2, cy + title_h + 0.08, width - 0.4, 0.5, hint,
         size=10.5, color=MUTED, align=PP_ALIGN.CENTER)


def chrome(slide, num, total, eyebrow, title, accent=BLUE):
    """Clean editorial header & footer without heavy boxes."""
    set_bg(slide, BG)
    rect(slide, 0, 0, 3.0, 0.055, fill=accent)
    rect(slide, 3.0, 0, 10.333, 0.055, fill=NAVY)
    text(slide, 0.65, 0.28, 9.5, 0.25, eyebrow.upper(), size=9.5, color=accent, bold=True)
    text(slide, 0.65, 0.54, 10.6, 0.5, title, size=25, color=NAVY, bold=True)
    if LOGO_PATH.exists():
        slide.shapes.add_picture(str(LOGO_PATH), Inches(11.82), Inches(0.26), height=Inches(0.68))
    rect(slide, 0.65, 1.2, 12.033, 0.015, fill=LINE)
    rect(slide, 0.65, 7.04, 12.033, 0.012, fill=LINE)
    text(slide, 0.65, 7.12, 7.5, 0.24, "MedQueue · Алматы  |  IT Startups · AlmaU", size=9.5, color=MUTED)
    text(slide, 11.2, 7.12, 1.483, 0.24, f"{num:02d} / {total:02d}",
         size=9.5, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)


def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    TOTAL = 10

    # ── SLIDE 1: Cover ──────────────────────────────────────────────────────────
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, BG)
    rect(s1, 0, 0, 0.14, 7.5, fill=BLUE)

    # Left crisp dark navy editorial panel (flat, no shadow, sharp edges)
    rect(s1, 0.65, 0.65, 6.45, 6.2, fill=NAVY)
    rect(s1, 1.1, 1.12, 1.1, 0.06, fill=BLUE_BRIGHT)
    text(s1, 1.1, 1.3, 5.5, 0.28, "IT STARTUPS · ЭКЗАМЕН · ALMAU", size=10, color=RGBColor(0x93, 0xC5, 0xFD), bold=True)
    text(s1, 1.1, 1.72, 5.5, 0.85, "MedQueue", size=46, color=WHITE, bold=True)
    text(s1, 1.1, 2.65, 5.5, 0.85, "Онлайн-запись к стоматологу\nв Алматы без звонков",
         size=22, color=RGBColor(0xE2, 0xE8, 0xF0), bold=True, line_spacing=1.2)
    text(s1, 1.1, 3.72, 5.4, 0.65,
         "Поиск клиники, свободные слоты врачей\nи автоматическая комиссия сервиса с каждой записи.",
         size=13, color=RGBColor(0xB8, 0xC7, 0xDC), line_spacing=1.28)

    rect(s1, 1.1, 4.78, 5.5, 0.015, fill=RGBColor(0x28, 0x39, 0x5E))
    text(s1, 1.1, 4.98, 1.5, 0.25, "САЙТ", size=9.5, color=RGBColor(0x93, 0xC5, 0xFD), bold=True)
    text(s1, 2.35, 4.96, 4.3, 0.3, "med-queue.app  ·  medqueue-hs9r.onrender.com", size=12, color=WHITE, bold=True)

    text(s1, 1.1, 5.38, 1.5, 0.25, "GITHUB", size=9.5, color=RGBColor(0x93, 0xC5, 0xFD), bold=True)
    text(s1, 2.35, 5.36, 4.3, 0.3, "github.com/Axmed-art/MedQueue", size=11.5, color=RGBColor(0xB8, 0xC7, 0xDC))

    text(s1, 1.1, 5.78, 1.5, 0.25, "КОМАНДА", size=9.5, color=RGBColor(0x6E, 0xE7, 0xB7), bold=True)
    text(s1, 2.35, 5.76, 4.3, 0.3, "А. Нұрболат · Д. Самира (MedLink, 2 чел.)", size=12, color=WHITE, bold=True)

    # Right column: clean logo strip + screenshot frame
    if LOGO_PATH.exists():
        s1.shapes.add_picture(str(LOGO_PATH), Inches(7.45), Inches(0.68), height=Inches(0.92))
    text(s1, 8.75, 0.82, 3.8, 0.3, "Сервис онлайн-записи к стоматологу", size=13, color=NAVY, bold=True)
    text(s1, 8.75, 1.14, 3.8, 0.35, "Свой брендбук, живой сайт и реальные продажи", size=11, color=MUTED)
    rect(s1, 7.45, 1.75, 5.23, 0.015, fill=LINE)

    frame(s1, 7.45, 2.0, 5.23, 4.85,
          "INDEX.HTML",
          "Скриншот главного экрана сайта",
          "Вставьте сюда первый экран сайта\n(чтобы за 5 секунд было понятно, что это и как записаться)",
          accent=BLUE)

    # ── SLIDE 2: UX in 5 seconds (10 pts) ───────────────────────────────────────
    s2 = prs.slides.add_slide(blank)
    chrome(s2, 2, TOTAL, "Критерий 4 · UX и контент (10 баллов)",
           "За 5 секунд понятно, что это и как записаться")

    steps = [
        ("01", "Найти клинику", "Поиск, фильтр услуг, Kaspi Red, рассрочка, 2ГИС."),
        ("02", "Выбрать слот и цену", "Живое расписание врача и точная цена в ₸."),
        ("03", "Забронировать онлайн", "Моментальная запись, перенос и отмена за 2+ часа."),
    ]
    for i, (n, st, sd) in enumerate(steps):
        y = 1.52 + i * 1.18
        text(s2, 0.65, y, 0.85, 0.6, n, size=30, color=BLUE, bold=True)
        text(s2, 1.55, y + 0.05, 4.95, 0.34, st, size=16.5, color=NAVY, bold=True)
        text(s2, 1.55, y + 0.4, 4.95, 0.45, sd, size=12, color=MUTED)
        rect(s2, 0.65, y + 0.98, 5.85, 0.012, fill=LINE)

    text(s2, 0.65, 5.18, 5.85, 0.26, "ЗВОНКИ VS MEDQUEUE", size=10, color=NAVY, bold=True)
    bullets(s2, 0.65, 5.5, 5.85, 1.3, [
        ("Обычная запись:", "нужно звонить, цена и свободные окна неясны."),
        ("MedQueue:", "свободные часы и цена в ₸ видны сразу + email на почту."),
    ], size=12, accent=BLUE, space_after=8)

    frame(s2, 6.85, 1.52, 5.83, 5.3,
          "CLINICS.HTML / CLINIC.HTML",
          "Скриншот каталога или карточки клиники",
          "Фильтр услуг, адреса, 2ГИС и выбор времени приёма",
          accent=BLUE)

    # ── SLIDE 3: 100% Site Readiness (20 pts) ───────────────────────────────────
    s3 = prs.slides.add_slide(blank)
    chrome(s3, 3, TOTAL, "Критерий 1 · Готовность сайта (20 баллов)",
           "Сайт работает на 100% без заглушек", accent=MINT)

    cols = [
        ("Пациент", BLUE, [
            "Каталог, фильтры и избранное",
            "Запись в реальные слоты",
            "Перенос и отмена (2+ часа)",
            "Отзывы и email (Resend)",
        ]),
        ("Клиника", NAVY, [
            "Заявка и модерация профиля",
            "Фото до 8 шт., 2ГИС, Kaspi Red",
            "Справочник врачей и слотов",
            "Контроль записей и комиссий",
        ]),
        ("Владелец сайта", MINT, [
            "Одобрение и удаление клиник",
            "Воронка аналитики за 30 дней",
            "Управление всеми записями",
            "Настройка % и расчётов",
        ]),
    ]
    for i, (ct, cc, citems) in enumerate(cols):
        x = 0.65 + i * 4.1
        rect(s3, x, 1.52, 1.4, 0.045, fill=cc)
        text(s3, x, 1.66, 3.6, 0.34, ct, size=15.5, color=NAVY, bold=True)
        bullets(s3, x, 2.1, 3.7, 2.2, citems, size=12.5, accent=cc, space_after=7)
        if i < 2:
            rect(s3, x + 3.9, 1.55, 0.012, 2.55, fill=LINE)

    frame(s3, 0.65, 4.38, 5.88, 2.45,
          "ACCOUNT.HTML",
          "Скриншот кабинета пациента",
          "Мои записи, перенос времени и форма отзыва",
          accent=BLUE)
    frame(s3, 6.8, 4.38, 5.88, 2.45,
          "ADMIN.HTML",
          "Скриншот кабинета клиники",
          "Расписание врачей, фото и блок расчётов",
          accent=MINT)

    # ── SLIDE 4: Sales & Monetization (20 pts) — Receipts & Chats Focus ─────────
    s4 = prs.slides.add_slide(blank)
    chrome(s4, 4, TOTAL, "Критерий 2 · Продажа и монетизация (20 баллов)",
           "Продажи и монетизация: реальные сделки и чеки", accent=MINT)

    text(s4, 0.65, 1.52, 3.85, 0.28, "КАК РАБОТАЮТ ПРОДАЖИ", size=10, color=MINT, bold=True)
    bullets(s4, 0.65, 1.88, 3.85, 2.9, [
        ("Платный заказ:", "пациент бронирует услугу по фиксированной цене в ₸."),
        ("Оплата:", "Kaspi / перевод / рассрочка в клинике."),
        ("Комиссия сервиса:", "автоматически начисляется в БД с каждой подтверждённой записи."),
        ("Расчёт:", "клиника переводит комиссию по реквизитам; админ подтверждает оплату."),
    ], size=12.5, accent=MINT, space_after=11)

    rect(s4, 0.65, 5.02, 3.85, 1.8, fill=MINT_SOFT, border=MINT, border_pt=0.75)
    text(s4, 0.88, 5.2, 3.4, 0.25, "ПОДТВЕРЖДЕНИЕ ПРОДАЖ", size=9.5, color=MINT, bold=True)
    text(s4, 0.88, 5.52, 3.4, 1.1,
         "Справа — 3 вертикальных слота под скриншоты с телефона:\nчеки Kaspi и переписки о покупке/оплате.",
         size=12, color=NAVY, line_spacing=1.25)

    frame(s4, 4.78, 1.52, 2.52, 5.3,
          "ЧЕК ОПЛАТЫ",
          "Чек оплаты\n(Kaspi / банк)",
          "Вертикальный\nскриншот чека",
          accent=MINT)
    frame(s4, 7.48, 1.52, 2.52, 5.3,
          "ПЕРЕПИСКА #1",
          "Переписка\nоб оплате #1",
          "Скрин диалога\nс клиентом",
          accent=BLUE)
    frame(s4, 10.18, 1.52, 2.5, 5.3,
          "ПЕРЕПИСКА / ЧЕК #2",
          "Переписка или\nвторой чек",
          "Доп. подтверждение\nпродажи",
          accent=MINT)

    # ── SLIDE 5: Original Design & Brandbook (20 pts) ───────────────────────────
    s5 = prs.slides.add_slide(blank)
    chrome(s5, 5, TOTAL, "Критерий 3 · Оригинальный дизайн (20 баллов)",
           "Свой брендбук, палитра и визуальная система")

    text(s5, 0.65, 1.52, 4.5, 0.26, "ЦВЕТА БРЕНДА (SITE.CSS)", size=10, color=BLUE, bold=True)
    swatches = [
        ("#111B35", "Deep Navy — заголовки и акценты", NAVY, WHITE),
        ("#1677D2", "Medical Blue — кнопки и навигация", BLUE, WHITE),
        ("#2879ED", "Action Blue — интерактивные элементы", BLUE_BRIGHT, WHITE),
        ("#F3F8FF", "Ice Surface — светлый фон сайта", RGBColor(0xF3, 0xF8, 0xFF), NAVY),
        ("#126B43", "Verified Mint — статусы и подтверждения", MINT, WHITE),
    ]
    for i, (hx, desc, col, tc) in enumerate(swatches):
        y = 1.92 + i * 0.66
        rect(s5, 0.65, y, 1.35, 0.46, fill=col, border=LINE)
        text(s5, 0.7, y + 0.1, 1.25, 0.26, hx, size=10.5, color=tc, bold=True, font=FONT_MONO, align=PP_ALIGN.CENTER)
        text(s5, 2.15, y + 0.08, 3.6, 0.3, desc, size=12, color=INK)

    if LOGO_PATH.exists():
        slide.shapes if False else None
        rect(s5, 0.65, 5.42, 1.45, 1.2, fill=WHITE, border=LINE)
        s5.shapes.add_picture(str(LOGO_PATH), Inches(0.72), Inches(5.5), height=Inches(1.04))
    text(s5, 2.3, 5.55, 3.4, 0.32, "Шрифт: Inter / Manrope", size=14, color=NAVY, bold=True)
    text(s5, 2.3, 5.92, 3.4, 0.6, "Авторский логотип + векторный favicon.svg\nбез стоковых картинок и ИИ-шаблонов.", size=12, color=MUTED)

    rect(s5, 6.05, 1.52, 0.015, 5.25, fill=LINE)
    specs = [
        ("01  Логотип и SVG-иконки", "Уникальный логотип medqueue-logo.jpg и контурные SVG-иконки нижней панели."),
        ("02  Собственные фото", "Реальные фото кабинетов и загрузка до 8 фотографий каждой клиникой."),
        ("03  Единый CSS-слой", "Все 8 страниц используют общие переменные в assets/site.css."),
        ("04  Mobile-first UX", "Нижнее меню в 4 вкладки для удобной записи с телефона за минуту."),
    ]
    for i, (st, sd) in enumerate(specs):
        y = 1.62 + i * 1.3
        text(s5, 6.45, y, 6.1, 0.28, st, size=12, color=BLUE, bold=True)
        text(s5, 6.45, y + 0.32, 6.1, 0.62, sd, size=13, color=INK)
        if i < 3:
            rect(s5, 6.45, y + 1.08, 6.1, 0.012, fill=LINE)

    # ── SLIDE 6: Tech Architecture & DB (10 pts part 1) ─────────────────────────
    s6 = prs.slides.add_slide(blank)
    chrome(s6, 6, TOTAL, "Критерий 5 · Техническая реализация (10 баллов)",
           "Стек технологий и база данных SQLite")

    rect(s6, 1.25, 1.88, 0.025, 3.4, fill=BLUE)
    nodes = [
        ("FRONTEND", "HTML5 · Tailwind · site.css · Vanilla JS", BLUE),
        ("BACKEND", "Python ThreadingHTTPServer (server.py, REST JSON)", NAVY),
        ("SQLITE", "medqueue.db — 12 таблиц + транзакции", MINT),
        ("DEPLOY", "Resend Email API · Render · Azure App Service", MUTED),
    ]
    for i, (nt, nd, nc) in enumerate(nodes):
        y = 1.58 + i * 1.06
        rect(s6, 1.13, y + 0.14, 0.26, 0.26, fill=BG, border=nc, border_pt=2.0)
        text(s6, 1.65, y, 4.4, 0.26, nt, size=10, color=nc, bold=True, font=FONT_MONO)
        text(s6, 1.65, y + 0.28, 4.6, 0.38, nd, size=13, color=INK)

    rect(s6, 0.65, 5.75, 5.6, 1.08, fill=NAVY)
    text(s6, 0.88, 5.9, 5.15, 0.25, "ЗАЩИТА ОТ ДВОЙНОГО БРОНИРОВАНИЯ", size=9.5, color=RGBColor(0x93, 0xC5, 0xFD), bold=True)
    text(s6, 0.88, 6.2, 5.15, 0.48, "Транзакция BEGIN IMMEDIATE + уникальный индекс на slot_id исключают двойную бронь.", size=12, color=WHITE)

    rect(s6, 6.55, 1.52, 0.015, 5.28, fill=LINE)
    text(s6, 6.9, 1.52, 5.7, 0.3, "12 ТАБЛИЦ SQLITE", size=10.5, color=MINT, bold=True)
    db_rows = [
        ("Клиники и люди", "accounts · doctors · clinic_photos · favorites"),
        ("Запись и отзывы", "slots · appointments · reviews"),
        ("Деньги платформы", "platform_settings · clinic_commissions"),
        ("Сессии и события", "sessions · auth_tokens · analytics_events"),
    ]
    for i, (dg, dt) in enumerate(db_rows):
        y = 2.02 + i * 1.18
        text(s6, 6.9, y, 5.6, 0.28, dg.upper(), size=10, color=MUTED, bold=True)
        text(s6, 6.9, y + 0.32, 5.6, 0.42, dt, size=14.5, color=NAVY, bold=True)
        if i < 3:
            rect(s6, 6.9, y + 0.92, 5.6, 0.012, fill=LINE)

    # ── SLIDE 7: Security, SEO & Analytics (10 pts part 2) ──────────────────────
    s7 = prs.slides.add_slide(blank)
    chrome(s7, 7, TOTAL, "Критерий 5 · Техническая реализация (продолжение)",
           "Безопасность, базовое SEO и продуктовая аналитика")

    bands = [
        ("Безопасность", NAVY, [
            "PBKDF2-HMAC-SHA256 (310 000 итераций + соль)",
            "hmac.compare_digest против timing-атак",
            "Сессии HttpOnly; SameSite=Lax (SHA-256 хэш в БД)",
            "RBAC-роли, защита Path Traversal, запрет CVV",
        ]),
        ("Базовое SEO", BLUE, [
            "robots.txt (запрет /api/) и sitemap.xml",
            "Уникальные title, description и canonical",
            "OpenGraph (ru_KZ) для мессенджеров и соцсетей",
            "meta robots='noindex,nofollow' для личного кабинета",
        ]),
        ("Аналитика", MINT, [
            "Собственный трекер assets/analytics.js (keepalive)",
            "Воронка в БД: clinic_view → booking_start → booking_complete",
            "Дашборд конверсии за 30 дней в site-admin.html",
        ]),
    ]
    for i, (btag, bcol, bitems) in enumerate(bands):
        y = 1.52 + i * 1.78
        rect(s7, 0.65, y + 0.08, 0.07, 1.35, fill=bcol)
        text(s7, 0.95, y + 0.06, 2.35, 0.4, btag, size=17, color=NAVY, bold=True)
        bullets(s7, 3.45, y + 0.04, 9.2, 1.5, bitems, size=13, accent=bcol, space_after=5)
        if i < 2:
            rect(s7, 0.65, y + 1.62, 12.033, 0.012, fill=LINE)

    # ── SLIDE 8: Users & Validation (10 pts) ────────────────────────────────────
    s8 = prs.slides.add_slide(blank)
    chrome(s8, 8, TOTAL, "Критерий 6 · Пользователи и валидация (10 баллов)",
           "Пользователи, обратная связь и метрики")

    text(s8, 0.65, 1.52, 5.5, 0.26, "ЧТО ВСТРОЕНО В ПРОДУКТ", size=10, color=BLUE, bold=True)
    bullets(s8, 0.65, 1.9, 5.5, 2.2, [
        ("Отзывы после визита:", "рейтинг 1–5 и комментарий на странице клиники."),
        ("Обратная связь:", "форма оценки первого экрана на лендинге."),
        ("Воронка 30 дней:", "автоматический учёт конверсии в БД."),
    ], size=13, accent=BLUE, space_after=10)

    rect(s8, 0.65, 4.3, 5.5, 2.52, fill=NAVY)
    text(s8, 0.88, 4.48, 5.0, 0.26, "МЕТРИКИ В SITE-ADMIN.HTML", size=9.5, color=RGBColor(0x93, 0xC5, 0xFD), bold=True)
    events = [
        ("01  clinic_view", "Просмотры клиник"),
        ("02  booking_start", "Начато записей"),
        ("03  booking_complete", "Подтверждено записей"),
    ]
    for i, (ec, el) in enumerate(events):
        y = 4.92 + i * 0.58
        text(s8, 0.88, y, 2.6, 0.3, ec, size=11.5, color=RGBColor(0x93, 0xC5, 0xFD), bold=True, font=FONT_MONO)
        text(s8, 3.4, y, 2.55, 0.3, el, size=12, color=WHITE, align=PP_ALIGN.RIGHT)
        if i < 2:
            rect(s8, 0.88, y + 0.42, 5.04, 0.01, fill=RGBColor(0x28, 0x39, 0x5E))

    frame(s8, 6.5, 1.52, 6.18, 2.52,
          "МЕТРИКИ · SITE-ADMIN.HTML",
          "Скриншот метрик из админки",
          "Воронка за 30 дней и число записей / клиник",
          accent=MINT)
    frame(s8, 6.5, 4.3, 6.18, 2.52,
          "ОТЗЫВЫ И ПЕРЕПИСКИ",
          "Скриншот отзывов и переписок",
          "Реальная обратная связь от пациентов и клиник",
          accent=BLUE)

    # ── SLIDE 9: Team (2 people) ────────────────────────────────────────────────
    s9 = prs.slides.add_slide(blank)
    chrome(s9, 9, TOTAL, "Команда проекта · MedLink (2 человека)",
           "Распределение ролей и зона ответственности")

    rect(s9, 6.66, 1.58, 0.015, 5.1, fill=LINE)

    rect(s9, 0.65, 1.58, 2.0, 0.055, fill=BLUE)
    text(s9, 0.65, 1.76, 5.5, 0.25, "BACKEND · БАЗА ДАННЫХ · ДЕПЛОЙ", size=10, color=BLUE, bold=True)
    text(s9, 0.65, 2.06, 5.5, 0.5, "А. Нұрболат", size=26, color=NAVY, bold=True)
    bullets(s9, 0.65, 2.82, 5.5, 3.6, [
        ("REST API:", "сервер server.py (1700+ строк)."),
        ("База SQLite:", "12 таблиц и атомарное бронирование."),
        ("Безопасность:", "PBKDF2, сессии, роли, запрет CVV."),
        ("Биллинг и деплой:", "логика комиссий, Resend, Render / Azure."),
    ], size=13.5, accent=BLUE, space_after=14)

    rect(s9, 7.05, 1.58, 2.0, 0.055, fill=MINT)
    text(s9, 7.05, 1.76, 5.5, 0.25, "FRONTEND · ДИЗАЙН · UX И SEO", size=10, color=MINT, bold=True)
    text(s9, 7.05, 2.06, 5.5, 0.5, "Д. Самира", size=26, color=NAVY, bold=True)
    bullets(s9, 7.05, 2.82, 5.5, 3.6, [
        ("Брендбук:", "палитра, логотип, единый стиль site.css."),
        ("Клиентская часть:", "index, clinics, clinic, booking, account."),
        ("Админки:", "кабинет клиники и панель владельца."),
        ("UX и SEO:", "сценарий в 3 шага, мобильное меню, OpenGraph."),
    ], size=13.5, accent=MINT, space_after=14)

    # ── SLIDE 10: Summary & Next Steps ──────────────────────────────────────────
    s10 = prs.slides.add_slide(blank)
    chrome(s10, 10, TOTAL, "Итоги защиты · Готовность к росту",
           "MedQueue готов к работе и масштабированию", accent=MINT)

    text(s10, 0.65, 1.52, 5.5, 0.28, "ГОТОВО НА 100%", size=10.5, color=MINT, bold=True)
    bullets(s10, 0.65, 1.94, 5.6, 3.0, [
        "Рабочий сайт без заглушек на живом домене",
        "Проверенные продажи, чеки и учёт комиссий",
        "Свой брендбук, логотип, фото и SVG-иконки",
        "12 таблиц SQLite, PBKDF2, SEO и аналитика",
    ], size=13.5, accent=MINT, space_after=12)

    rect(s10, 6.6, 1.52, 0.015, 3.3, fill=LINE)
    text(s10, 6.95, 1.52, 5.5, 0.28, "СЛЕДУЮЩИЕ ШАГИ", size=10.5, color=BLUE, bold=True)
    bullets(s10, 6.95, 1.94, 5.6, 3.0, [
        ("Kaspi Pay API:", "онлайн-предоплата сразу при бронировании."),
        ("WhatsApp / Telegram:", "автонапоминания пациентам за 24 часа."),
        ("Масштабирование:", "новые клиники Алматы и выход в Астану."),
    ], size=13.5, accent=BLUE, space_after=14)

    rect(s10, 0.65, 5.25, 12.033, 1.5, fill=NAVY)
    text(s10, 1.0, 5.48, 8.2, 0.45, "Спасибо за внимание! Готовы ответить на вопросы.",
         size=21, color=WHITE, bold=True)
    text(s10, 1.0, 6.02, 8.2, 0.45, "med-queue.app   ·   medqueue-hs9r.onrender.com   ·   Команда MedLink",
         size=12, color=RGBColor(0x93, 0xC5, 0xFD), bold=True)
    if LOGO_PATH.exists():
        rect(s10, 10.85, 5.4, 1.5, 1.2, fill=WHITE)
        s10.shapes.add_picture(str(LOGO_PATH), Inches(10.95), Inches(5.46), height=Inches(1.08))

    prs.save(OUT_PATH)
    print(f"Saved: {OUT_PATH}")


if __name__ == "__main__":
    build()
