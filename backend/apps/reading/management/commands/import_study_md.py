"""
Import study notes, quote candidates and vocabulary from a structured .md file.

Usage:
    python manage.py import_study_md ../docs/Lestvica_Pouka_01.md --dry-run
    python manage.py import_study_md ../docs/Lestvica_Pouka_01.md
    python manage.py import_study_md ../docs/Lestvica_Pouka_01.md --promote-quotes
    python manage.py import_study_md ../docs/Ohridski_Prolog_11-14.md --promote-quotes

File format (see docs/Lestvica_Pouka_01.md):
    # Title
    - work: <book title>          (used to find the book)
    - author: <author>
    - chapter: <n>                (Prolog: old-calendar date "MM-DD", e.g. 11-14)
    ---
    ## STUDY NOTES
    ### SN-01
    - type: quote/passage | note | question | insight
    - chapter: 1
    - page: 21            (ranges like 25–26 use the first page)
    - reference: ...      ("—" = none; source passage, appended to the note text)
    - cross_reference: .. (optional, appended as "Упореди: …")
    - themes: a, b        (optional; becomes the note's reference = themes in the sidebar)
    - part: <key>         (optional; month "11", bible book "mt" — see structure.py)
    - section_type: беседа   (optional; житије | песма | расуђивање | созерцање | беседа)
    - section: <title>    (optional; title of the passage, e.g. "О Павлу сужњу")
    - highlight: <which highlighted sentence this note belongs to> (optional, shown as "Уз истакнуто: …")
    - quote_candidate: yes|no
    <body in markdown: > quotes, **bold**, *italic*, - lists, ==highlight==>
      ==…== marks a sentence to highlight: it is stored in the note's highlights
      (shown yellow in Study mode) and the markers are removed from the text.
    ## ВОКАБУЛАР (or VOCABULARY)
    ### VOC-01 — word
    - page: 21
    - значење: <definition>              (or: meaning / definition)
    - изворна реченица: <sentence>       (or: context / sentence)

The book's study structure (Book.study_structure) decides how chapter/part
are stored: for a calendar book "11-14" becomes part 11, chapter 14.

Re-running is safe: notes with identical text and words already saved
for the same book are skipped.

--replace redoes the day(s) in the file: the existing notes at those
locations (and the quotes promoted from them) are deleted first, together
with the contribution points they gave; words that already exist get the
new definition / sentence instead of being skipped.
"""
import html
import re
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q

from apps.books.models import Book
from apps.reading import structure as st
from apps.reading.models import Quote, QuoteTag, UserBook, VocabularyWord
from apps.reading.models_study import StudyNote

NOTE_TYPES = {
    'quote/passage': 'quote', 'quote': 'quote', 'passage': 'quote', 'цитат': 'quote',
    'note': 'note', 'белешка': 'note',
    'question': 'question', 'питање': 'question',
    'insight': 'insight', 'увид': 'insight',
}
DEFINITION_KEYS = ('значење', 'znacenje', 'značenje', 'meaning', 'definition')
CONTEXT_KEYS = ('изворна реченица', 'izvorna recenica', 'izvorna rečenica', 'context', 'sentence')
EMPTY_VALUES = {'', '—', '-', '–', 'none', 'нема', '[допунити]'}
THEME_KEYS = ('themes', 'теме', 'teme')

CYR_TO_LAT = dict(zip('абвгдђежзијклљмнњопрстћуфхцчџш',
                      ['a', 'b', 'v', 'g', 'd', 'đ', 'e', 'ž', 'z', 'i', 'j', 'k', 'l', 'lj', 'm', 'n',
                       'nj', 'o', 'p', 'r', 's', 't', 'ć', 'u', 'f', 'h', 'c', 'č', 'dž', 'š']))


def to_latin(text):
    return ''.join(CYR_TO_LAT.get(ch, ch) for ch in (text or '').lower())
CANDIDATE_TAG = 'kandidat za citat'

META_RE = re.compile(r'^- ([^:\n]{1,40}):\s*(.*)$')


def md_to_app_html(text):
    """Convert the small markdown subset used in the notes into the plain
    text + inline HTML the StudyNoteCard renders (whitespace-pre-wrap, v-html)."""
    lines = []
    for line in text.strip().split('\n'):
        stripped = line.rstrip()
        if stripped.strip() == '---':
            continue
        if stripped.startswith('>'):
            stripped = stripped[1:].lstrip()
        elif re.match(r'^\s*[-*] ', stripped):
            stripped = re.sub(r'^\s*[-*] ', '• ', stripped)
        lines.append(stripped)
    out = html.escape('\n'.join(lines), quote=False)
    out = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', out)
    out = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<i>\1</i>', out)
    out = re.sub(r'\n{3,}', '\n\n', out)
    return out.strip()


HIGHLIGHT_RE = re.compile(r'==(.+?)==', re.S)
NOTE_ID_RE = re.compile(r'(?:\b(?:уз|uz)\s+)?\bSN-\d+\b(?:\s*(?:,|и|i)\s*SN-\d+\b)*', re.I)


def extract_highlights(content):
    """'a ==b== c' → ('a b c', [{'text': 'b', ...}]) in the shape StudyNoteCard uses."""
    texts = [m.strip() for m in HIGHLIGHT_RE.findall(content)]
    clean = HIGHLIGHT_RE.sub(lambda m: m.group(1), content)
    highlights = []
    for t in texts:
        start = clean.find(t)
        highlights.append({'text': t, 'startOffset': start, 'endOffset': start + len(t)})
    return clean, highlights


def strip_note_ids(value):
    """"уз SN-01; уп. Рим 12, 18" → "уп. Рим 12, 18" (file ids mean nothing in the app)."""
    parts = [NOTE_ID_RE.sub('', p).strip(' ,–—-') for p in (value or '').split(';')]
    return '; '.join(p for p in parts if p)


def highlight_label(value):
    """"SN-01 – „A“ (1. пасус); „B…“ (2. пасус)" → "„A“; „B…“"."""
    value = re.sub(r'(^|;)\s*SN-\d+\s*[–—-]\s*', lambda m: '; ' if m.group(1) else '', value or '')
    value = re.sub(r'\s*\([^)]*пасус[^)]*\)', '', value)
    return value.strip()


def parse_page(value):
    m = re.match(r'\s*(\d+)', value or '')
    return int(m.group(1)) if m else None


def split_meta(block):
    """Split a section into its leading '- key: value' lines and the body."""
    meta, body_lines, in_meta = {}, [], True
    for line in block.split('\n'):
        if in_meta:
            m = META_RE.match(line)
            if m:
                meta[m.group(1).strip().lower()] = m.group(2).strip()
                continue
            if not line.strip() and not meta:
                continue
            in_meta = False
        body_lines.append(line)
    return meta, '\n'.join(body_lines).strip()


def parse_file(text):
    header_text, _, rest = text.partition('\n## ')
    header, _ = split_meta(header_text.split('\n', 1)[-1])  # first meta block only
    notes, vocab = [], []
    for part in re.split(r'\n(?=## )', '\n## ' + rest):
        title, _, part_body = part.partition('\n')
        title = title.lstrip('#').strip().upper()
        is_vocab = any(k in title for k in ('ВОКАБУЛАР', 'VOKABULAR', 'VOCAB'))
        for section in re.split(r'\n(?=### )', '\n' + part_body)[1:]:
            heading, _, block = section.strip().partition('\n')
            heading = heading.lstrip('#').strip()
            meta, body = split_meta(block)
            if not meta and not body.strip('-\n '):
                continue  # bare subheading (e.g. a chapter sub-title), not an entry
            if is_vocab:
                word = re.split(r'\s+[—–-]\s+', heading, maxsplit=1)[-1].strip()
                vocab.append({'id': heading.split()[0], 'word': word, **meta})
            else:
                notes.append({'id': heading, 'body': body, **meta})
    return header, notes, vocab


def first_key(d, keys):
    for k in keys:
        if d.get(k):
            return d[k]
    return ''


def location_fields(entry, header, structure):
    """part / chapter / section / section_title for one entry."""
    chapter = (entry.get('chapter') or header.get('chapter') or '').strip()
    part = (entry.get('part') or header.get('part') or '').strip()
    if structure and structure['preset'] == 'calendar':
        m = re.fullmatch(r'(\d{1,2})-(\d{1,2})', chapter)
        if m:
            part, chapter = m.group(1), m.group(2)
    # "расуђивање, беседа": a note about two sections goes with the last one
    section = (entry.get('section_type') or '').split(',')[-1].strip().lower()
    title = (entry.get('section') or '').strip()
    return {'part': part, 'chapter': chapter, 'section': section,
            'section_title': '' if title.lower() in EMPTY_VALUES else title}


class Command(BaseCommand):
    help = 'Import study notes, quote candidates and vocabulary from a .md file'

    def add_arguments(self, parser):
        parser.add_argument('path')
        parser.add_argument('--user', default='branislav',
                            help='Email or first name (default: branislav)')
        parser.add_argument('--book-id', type=int,
                            help='Book id; default: look up by the "work" header')
        parser.add_argument('--reference', default=None,
                            help='Themes (reference) for every note; default: the "themes" field')
        parser.add_argument('--promote-quotes', action='store_true',
                            help='Also add quote_candidate: yes entries to the Quotes collection')
        parser.add_argument('--replace', action='store_true',
                            help='Delete existing notes at the file\'s locations (and quotes promoted '
                                 'from them) before importing; update existing words')
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **opts):
        path = Path(opts['path'])
        if not path.exists():
            raise CommandError(f'File not found: {path}')
        header, notes, vocab = parse_file(path.read_text(encoding='utf-8'))

        user = self.get_user(opts['user'])
        book = self.get_book(opts['book_id'], header.get('work'))
        self.structure = st.resolve(book)
        user_book = UserBook.objects.filter(user=user, book=book).first()
        author = header.get('author') or ', '.join(a.name for a in book.authors.all())

        self.stdout.write(f'User: {user.email} | Book: #{book.id} {book.title} | '
                          f'UserBook: {user_book.id if user_book else "—"} | '
                          f'Structure: {self.structure["preset"] if self.structure else "—"}')
        self.stdout.write(f'Parsed {len(notes)} study notes, {len(vocab)} vocabulary words\n')

        with transaction.atomic():
            if opts['replace']:
                self.replace_locations(notes, header, user, book)
            counts = self.import_notes(notes, header, user, book, user_book, opts)
            counts += self.import_vocab(vocab, header, user, book, author, opts['replace'])
            if opts['dry_run']:
                transaction.set_rollback(True)

        prefix = '[DRY RUN] ' if opts['dry_run'] else ''
        self.stdout.write(self.style.SUCCESS(
            f'\n{prefix}Notes: {counts[0]} created, {counts[1]} skipped | '
            f'Quotes: {counts[2]} created | Vocabulary: {counts[3]} created, {counts[4]} skipped'))

    # ---------------------------------------------------------------- lookups
    def get_user(self, ident):
        User = get_user_model()
        qs = User.objects.filter(Q(email__iexact=ident) | Q(first_name__iexact=ident)
                                 | Q(email__istartswith=ident + '.') | Q(email__istartswith=ident + '@'))
        if qs.count() != 1:
            raise CommandError(f'User "{ident}" matched {qs.count()} users')
        return qs.get()

    def get_book(self, book_id, work):
        if book_id:
            return Book.objects.get(pk=book_id)
        if not work:
            raise CommandError('No "work" in the file header; pass --book-id')
        qs = Book.objects.filter(title__iexact=work)
        if not qs.exists():  # "Охридски пролог" in the file, "Ohridski prolog" in the catalog
            latin = to_latin(work)
            ids = [b.id for b in Book.objects.filter(title__iexact=latin)] or [
                b.id for b in Book.objects.filter(title__istartswith=latin[:4])
                if to_latin(b.title) == latin]
            qs = Book.objects.filter(pk__in=ids)
        if qs.count() != 1:
            found = ', '.join(f'#{b.id} {b.title}' for b in qs[:10]) or 'none'
            raise CommandError(f'Book "{work}" matched {qs.count()} books ({found}); pass --book-id')
        return qs.get()

    def calendar_dates(self, text):
        """"Охридски пролог, 11-18" → "Охридски пролог, 18. новембар" in a calendar book."""
        if not self.structure or self.structure['preset'] != 'calendar':
            return text
        names = {p['key']: p['name'].lower() for p in self.structure['parts']}

        def repl(m):
            month = str(int(m.group(1)))
            return f'{int(m.group(2))}. {names[month]}' if month in names else m.group(0)
        return re.sub(r'(?<![\d,])\b(\d{1,2})-(\d{1,2})\b(?![\d–-])', repl, text)

    # ---------------------------------------------------------------- replace
    def replace_locations(self, notes, header, user, book):
        from apps.contributions.models import ContributionLog, UserReputation
        from django.db.models import F

        places = {(loc['part'], loc['chapter']) for loc in
                  (location_fields(n, header, self.structure) for n in notes) if loc['chapter']}
        for part, chapter in sorted(places):
            old_notes = StudyNote.objects.filter(user=user, book=book, part=part, chapter=chapter)
            old_quotes = Quote.objects.filter(source_study_note__in=old_notes)
            targets = [('StudyNote', list(old_notes.values_list('id', flat=True))),
                       ('Quote', list(old_quotes.values_list('id', flat=True)))]
            # give back the points those entries earned
            for content_type, ids in targets:
                for log in ContributionLog.objects.filter(user=user, content_type=content_type, object_id__in=ids):
                    field = f'{log.category}_points'
                    UserReputation.objects.filter(user=user).update(
                        **{field: F(field) - log.awarded_points},
                        total_points=F('total_points') - log.awarded_points,
                        total_contributions=F('total_contributions') - 1)
                    log.delete()
            n_quotes = len(targets[1][1])
            old_quotes.delete()
            n_notes = old_notes.count()
            old_notes.delete()
            self.stdout.write(self.style.WARNING(
                f'  replace {"/".join(x for x in (part, chapter) if x)}: '
                f'deleted {n_notes} notes, {n_quotes} quotes'))

    # ------------------------------------------------------------------ notes
    def import_notes(self, notes, header, user, book, user_book, opts):
        created = skipped = quotes = 0
        tag = None
        for n in notes:
            loc = location_fields(n, header, self.structure)
            themes = opts['reference'] if opts['reference'] is not None else first_key(n, THEME_KEYS)
            reference = '' if themes.lower() in EMPTY_VALUES else themes
            note_type = NOTE_TYPES.get(n.get('type', 'note').lower(), 'note')
            body, highlights = extract_highlights(md_to_app_html(n['body']))
            content = body
            for key, label, clean in (('highlight', 'Уз истакнуто', highlight_label),
                                      ('reference', 'Референца', strip_note_ids),
                                      ('cross_reference', 'Упореди', strip_note_ids)):
                value = n.get(key, '')
                if value.lower() in EMPTY_VALUES:
                    continue
                value = clean(value)
                if key == 'cross_reference':
                    value = self.calendar_dates(value)
                if value and value.lower() not in EMPTY_VALUES:
                    content += f'\n\n<i>{label}: {html.escape(value, quote=False)}</i>'
            is_candidate = n.get('quote_candidate', '').lower() in ('yes', 'да', 'da', 'true')

            where = '/'.join(x for x in (loc['part'], loc['chapter'], loc['section']) if x)
            label = f"{n['id']:<7} {note_type:<8} {where:<16}"
            note = StudyNote.objects.filter(user=user, book=book, content=content).first()
            if note:
                skipped += 1
                if not (is_candidate and opts['promote_quotes'] and not note.is_promoted_to_quote):
                    self.stdout.write(f'  skip   {label} (already exists)')
                    continue
            else:
                note = StudyNote.objects.create(
                    user=user, book=book, user_book=user_book,
                    reference=reference, note_type=note_type, content=content,
                    page_number=parse_page(n.get('page')), highlights=highlights or None, **loc,
                )
                created += 1
            marks = f' ✎ {len(highlights)} highlight(s)' if highlights else ''
            if is_candidate:
                marks += ' ★ candidate'
                if not opts['promote_quotes']:
                    # mark it for later; once it is a quote the tag is redundant
                    if tag is None:
                        tag, _ = QuoteTag.objects.get_or_create(
                            user=user, slug='kandidat-za-citat',
                            defaults={'name': CANDIDATE_TAG, 'color': '#f97316'})
                    note.tags.add(tag)
                else:
                    quote = Quote.objects.create(
                        user=user, book=book, user_book=user_book,
                        book_title=book.title,
                        book_author=', '.join(a.name for a in book.authors.all()),
                        text=body,
                        page_number=note.page_number, **loc,
                    )
                    note.is_promoted_to_quote = True
                    note.promoted_quote = quote
                    note.save(update_fields=['is_promoted_to_quote', 'promoted_quote'])
                    quotes += 1
                    marks += ' → quote'
            preview = re.sub(r'<[^>]+>|\s+', ' ', content).strip()[:60]
            self.stdout.write(f'  create {label} {preview}…{marks}')
        return [created, skipped, quotes]

    # ------------------------------------------------------------- vocabulary
    def import_vocab(self, vocab, header, user, book, author, replace=False):
        created = skipped = 0
        for v in vocab:
            word = v['word'][:1].upper() + v['word'][1:]
            # vocabulary is rendered as plain text: drop markdown emphasis
            definition = re.sub(r'\*+', '', first_key(v, DEFINITION_KEYS)).strip()
            context = re.sub(r'\*+', '', first_key(v, CONTEXT_KEYS)).strip()
            if len(context) >= 2 and context[0] in '„"“' and context[-1] in '“"”':
                context = context[1:-1]
            if not definition:
                self.stdout.write(self.style.WARNING(f"  warn   {v['id']} {word}: no definition, skipped"))
                skipped += 1
                continue
            loc = {k: val for k, val in location_fields(v, header, self.structure).items()
                   if k in ('part', 'chapter')}
            existing = VocabularyWord.objects.filter(user=user, book=book, word__iexact=word).first()
            if existing and replace:
                for k, val in dict(definition=definition, context=context,
                                   page_number=parse_page(v.get('page')), **loc).items():
                    setattr(existing, k, val)
                existing.save()  # keeps review progress
                skipped += 1
                self.stdout.write(f"  update {v['id']:<7} {word}")
                continue
            if existing:
                skipped += 1
                self.stdout.write(f"  skip   {v['id']:<7} {word} (already exists)")
                continue
            VocabularyWord.objects.create(
                user=user, book=book, book_title=book.title, book_author=author,
                word=word, definition=definition, context=context,
                page_number=parse_page(v.get('page')), **loc,
            )
            created += 1
            self.stdout.write(f"  create {v['id']:<7} {word}")
        return [created, skipped]
