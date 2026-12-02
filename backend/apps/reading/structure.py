"""
Book structure for study notes, quotes and vocabulary.

A book can declare how it is divided (Book.study_structure, a small JSON
like {"preset": "calendar"} or {"preset": "chapters", "chapter_label": "Поука"}).
Every note / quote / word then stores its location in up to three levels:

    part     – the big division, stored as a key   (month "11", bible book "mt")
    chapter  – the smaller division                (day "14", chapter "5", pouka "3")
    section  – a fixed kind of passage inside it   ("беседа", "житије" …)

plus a free `section_title` (e.g. "О Павлу сужњу") and a computed integer
`position` used to sort entries in book order.
"""
import datetime
import re

MONTHS = [
    ('1', 'Јануар', 'јан.'), ('2', 'Фебруар', 'феб.'), ('3', 'Март', 'мар.'),
    ('4', 'Април', 'апр.'), ('5', 'Мај', 'мај'), ('6', 'Јун', 'јун'),
    ('7', 'Јул', 'јул'), ('8', 'Август', 'авг.'), ('9', 'Септембар', 'сеп.'),
    ('10', 'Октобар', 'окт.'), ('11', 'Новембар', 'нов.'), ('12', 'Децембар', 'дец.'),
]
MONTH_DAYS = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

BIBLE_BOOKS = [
    # Old Testament
    ('gen', 'Постање', '1 Мој'), ('ex', 'Излазак', '2 Мој'), ('lev', 'Левитска', '3 Мој'),
    ('num', 'Бројеви', '4 Мој'), ('deut', 'Поновљени закони', '5 Мој'), ('josh', 'Исус Навин', 'ИсН'),
    ('judg', 'Судије', 'Суд'), ('ruth', 'Рута', 'Рут'), ('1sam', '1. Самуилова (1. Царства)', '1 Цар'),
    ('2sam', '2. Самуилова (2. Царства)', '2 Цар'), ('1kgs', '1. о царевима (3. Царства)', '3 Цар'),
    ('2kgs', '2. о царевима (4. Царства)', '4 Цар'), ('1chr', '1. Дневника', '1 Дн'),
    ('2chr', '2. Дневника', '2 Дн'), ('ezra', 'Јездра', 'Језд'), ('neh', 'Немија', 'Нем'),
    ('esth', 'Јестира', 'Јест'), ('job', 'Јов', 'Јов'), ('ps', 'Псалми', 'Пс'),
    ('prov', 'Приче Соломонове', 'Приче'), ('eccl', 'Проповедник', 'Проп'),
    ('song', 'Песма над песмама', 'Пнп'), ('isa', 'Исаија', 'Ис'), ('jer', 'Јеремија', 'Јер'),
    ('lam', 'Плач Јеремијин', 'Плач'), ('ezek', 'Језекиљ', 'Јез'), ('dan', 'Данило', 'Дан'),
    ('hos', 'Осија', 'Ос'), ('joel', 'Јоил', 'Јоил'), ('amos', 'Амос', 'Ам'), ('obad', 'Авдија', 'Авд'),
    ('jonah', 'Јона', 'Јона'), ('mic', 'Михеј', 'Мих'), ('nah', 'Наум', 'Наум'),
    ('hab', 'Авакум', 'Ав'), ('zeph', 'Софонија', 'Соф'), ('hag', 'Агеј', 'Аг'),
    ('zech', 'Захарија', 'Зах'), ('mal', 'Малахија', 'Мал'),
    # New Testament
    ('mt', 'Јеванђеље по Матеју', 'Мт'), ('mk', 'Јеванђеље по Марку', 'Мк'),
    ('lk', 'Јеванђеље по Луки', 'Лк'), ('jn', 'Јеванђеље по Јовану', 'Јн'),
    ('acts', 'Дела апостолска', 'Дап'), ('rom', 'Римљанима', 'Рим'),
    ('1cor', '1. Коринћанима', '1 Кор'), ('2cor', '2. Коринћанима', '2 Кор'),
    ('gal', 'Галатима', 'Гал'), ('eph', 'Ефесцима', 'Еф'), ('phil', 'Филипљанима', 'Флп'),
    ('col', 'Колошанима', 'Кол'), ('1thess', '1. Солуњанима', '1 Сол'),
    ('2thess', '2. Солуњанима', '2 Сол'), ('1tim', '1. Тимотеју', '1 Тим'),
    ('2tim', '2. Тимотеју', '2 Тим'), ('titus', 'Титу', 'Тит'), ('phlm', 'Филимону', 'Флм'),
    ('heb', 'Јеврејима', 'Јевр'), ('jas', 'Јаковљева', 'Јак'), ('1pet', '1. Петрова', '1 Пт'),
    ('2pet', '2. Петрова', '2 Пт'), ('1jn', '1. Јованова', '1 Јн'), ('2jn', '2. Јованова', '2 Јн'),
    ('3jn', '3. Јованова', '3 Јн'), ('jude', 'Јудина', 'Јуд'), ('rev', 'Откривење', 'Откр'),
]

PROLOG_SECTIONS = ['житије', 'песма', 'расуђивање', 'созерцање', 'беседа']

PRESETS = {
    'calendar': {
        'part_label': 'Месец',
        'chapter_label': 'Дан',
        'parts': [{'key': k, 'name': n, 'short': s, 'chapters': d}
                  for (k, n, s), d in zip(MONTHS, MONTH_DAYS)],
        'sections': PROLOG_SECTIONS,
        # Days are stored by the old (Julian) church calendar; the new one is shown too
        'calendar_offset': 13,
    },
    'bible': {
        'part_label': 'Књига',
        'chapter_label': 'Глава',
        'parts': [{'key': k, 'name': n, 'short': s} for k, n, s in BIBLE_BOOKS],
        'sections': [],
    },
    'chapters': {
        'part_label': '',
        'chapter_label': 'Поглавље',
        'parts': [],
        'sections': [],
    },
}
PRESET_LABELS = {'calendar': 'Календар (месец / дан)', 'bible': 'Библија (књига / глава)',
                 'chapters': 'Поглавља'}
OVERRIDABLE = ('part_label', 'chapter_label', 'sections', 'calendar_offset')


def resolve(book):
    """Return the full structure dict for a book, or None if it has none."""
    raw = getattr(book, 'study_structure', None) or {}
    preset = PRESETS.get(raw.get('preset'))
    if not preset:
        return None
    out = {'preset': raw['preset'], 'calendar_offset': 0, **preset}
    for key in OVERRIDABLE:
        if key in raw:
            out[key] = raw[key]
    return out


def _int(value):
    m = re.match(r'\s*(\d+)', str(value or ''))
    return int(m.group(1)) if m else None


def part_info(structure, part):
    if not structure or not part:
        return None, None
    for i, p in enumerate(structure['parts']):
        if p['key'] == str(part):
            return i + 1, p
    return None, None


def compute_position(structure, part, chapter, section):
    """Sortable integer: part (×100000) + chapter (×100) + section order."""
    chap = _int(chapter)
    part_idx, _ = part_info(structure, part)
    if chap is None and part_idx is None:
        return None
    sections = (structure or {}).get('sections') or []
    sec_idx = sections.index(section) + 1 if section in sections else (99 if section else 0)
    return (part_idx or 0) * 100000 + (chap or 0) * 100 + sec_idx


def new_calendar_date(month, day, offset):
    """Old-calendar month/day → new-calendar date (leap-year arithmetic)."""
    try:
        d = datetime.date(2024, int(month), int(day)) + datetime.timedelta(days=offset)
    except (TypeError, ValueError):
        return None
    return d


def location(structure, part, chapter, section='', section_title=''):
    """Human labels for an entry's location, for cards and filters."""
    chapter = (chapter or '').strip()
    out = {'part': part or '', 'chapter': chapter, 'section': section or '',
           'section_title': section_title or '', 'part_name': '', 'label': '', 'alt': ''}
    preset = structure and structure['preset']
    _, p = part_info(structure, part)
    if p:
        out['part_name'] = p['name']
    if preset == 'calendar' and p and _int(chapter):
        out['label'] = f'{_int(chapter)}. {p["name"].lower()}'
        new = new_calendar_date(part, _int(chapter), structure.get('calendar_offset') or 0)
        if new and structure.get('calendar_offset'):
            out['alt'] = f'{new.day}. {MONTHS[new.month - 1][2]}'
    elif preset == 'bible' and p:
        out['label'] = f'{p["short"]} {chapter}'.strip()
        out['alt'] = p['name']
    elif structure and chapter:
        label = structure.get('chapter_label') or ''
        out['label'] = f'{label} {chapter}'.strip()
    elif p:
        out['label'] = p['name']
    elif chapter:
        out['label'] = f'Ch. {chapter}'
    return out


def apply_position(obj):
    """Fill obj.position from its book's structure (called from model save)."""
    structure = resolve(obj.book) if getattr(obj, 'book_id', None) else None
    obj.position = compute_position(structure, obj.part, obj.chapter, obj.section)


def location_for(obj):
    structure = resolve(obj.book) if getattr(obj, 'book_id', None) else None
    return location(structure, obj.part, obj.chapter, obj.section, obj.section_title)


def public_structure(book):
    s = resolve(book)
    return {'book': book.id, 'structure': s, 'raw': book.study_structure or {},
            'presets': PRESET_LABELS}
