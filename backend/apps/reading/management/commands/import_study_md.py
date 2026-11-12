"""
Import study notes, quote candidates and vocabulary from a structured .md file.

Usage:
    python manage.py import_study_md ../docs/Lestvica_Pouka_01.md --dry-run
    python manage.py import_study_md ../docs/Lestvica_Pouka_01.md
    python manage.py import_study_md ../docs/Lestvica_Pouka_01.md --promote-quotes

File format (see docs/Lestvica_Pouka_01.md):
    # Title
    - work: <book title>          (used to find the book)
    - author: <author>
    - chapter: <n>
    ---
    ## STUDY NOTES
    ### SN-01
    - type: quote/passage | note | question | insight
    - chapter: 1
    - page: 21            (ranges like 25–26 use the first page)
    - reference: ...      ("—" = none; appended to the note text)
    - quote_candidate: yes|no
    <body in markdown: > quotes, **bold**, *italic*, - lists>
    ## ВОКАБУЛАР (or VOCABULARY)
    ### VOC-01 — word
    - page: 21
    - значење: <definition>              (or: meaning / definition)
    - изворна реченица: <sentence>       (or: context / sentence)

Re-running is safe: notes with identical text and words already saved
for the same book are skipped.
"""
import html
import re
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q

from apps.books.models import Book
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
EMPTY_VALUES = {'', '—', '-', '–', 'none', 'нема'}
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


class Command(BaseCommand):
    help = 'Import study notes, quote candidates and vocabulary from a .md file'

    def add_arguments(self, parser):
        parser.add_argument('path')
        parser.add_argument('--user', default='branislav',
                            help='Email or first name (default: branislav)')
        parser.add_argument('--book-id', type=int,
                            help='Book id; default: look up by the "work" header')
        parser.add_argument('--reference', default=None,
                            help='Reference label for the notes (default: "Поука <chapter>")')
        parser.add_argument('--promote-quotes', action='store_true',
                            help='Also add quote_candidate: yes entries to the Quotes collection')
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **opts):
        path = Path(opts['path'])
        if not path.exists():
            raise CommandError(f'File not found: {path}')
        header, notes, vocab = parse_file(path.read_text(encoding='utf-8'))

        user = self.get_user(opts['user'])
        book = self.get_book(opts['book_id'], header.get('work'))
        user_book = UserBook.objects.filter(user=user, book=book).first()
        author = header.get('author') or ', '.join(a.name for a in book.authors.all())

        self.stdout.write(f'User: {user.email} | Book: #{book.id} {book.title} | '
                          f'UserBook: {user_book.id if user_book else "—"}')
        self.stdout.write(f'Parsed {len(notes)} study notes, {len(vocab)} vocabulary words\n')

        with transaction.atomic():
            counts = self.import_notes(notes, header, user, book, user_book, opts)
            counts += self.import_vocab(vocab, header, user, book, author)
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
        if qs.count() != 1:
            found = ', '.join(f'#{b.id} {b.title}' for b in qs[:10]) or 'none'
            raise CommandError(f'Book "{work}" matched {qs.count()} books ({found}); pass --book-id')
        return qs.get()

    # ------------------------------------------------------------------ notes
    def import_notes(self, notes, header, user, book, user_book, opts):
        created = skipped = quotes = 0
        tag = None
        for n in notes:
            chapter = n.get('chapter') or header.get('chapter') or ''
            reference = opts['reference'] or (f'Поука {chapter}' if chapter else 'General')
            note_type = NOTE_TYPES.get(n.get('type', 'note').lower(), 'note')
            content = md_to_app_html(n['body'])
            src_ref = n.get('reference', '')
            if src_ref.lower() not in EMPTY_VALUES:
                content += f'\n\n<i>Референца: {html.escape(src_ref, quote=False)}</i>'
            is_candidate = n.get('quote_candidate', '').lower() in ('yes', 'да', 'da', 'true')

            label = f"{n['id']:<7} {note_type:<8} p.{n.get('page', '?'):<6}"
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
                    page_number=parse_page(n.get('page')), chapter=chapter,
                )
                created += 1
            marks = ''
            if is_candidate:
                if tag is None:
                    tag, _ = QuoteTag.objects.get_or_create(
                        user=user, slug='kandidat-za-citat',
                        defaults={'name': CANDIDATE_TAG, 'color': '#f97316'})
                note.tags.add(tag)
                marks = ' ★ candidate'
                if opts['promote_quotes']:
                    quote = Quote.objects.create(
                        user=user, book=book, user_book=user_book,
                        book_title=book.title,
                        book_author=', '.join(a.name for a in book.authors.all()),
                        text=md_to_app_html(n['body']),
                        page_number=note.page_number, chapter=chapter,
                    )
                    quote.tags.add(tag)
                    note.is_promoted_to_quote = True
                    note.promoted_quote = quote
                    note.save(update_fields=['is_promoted_to_quote', 'promoted_quote'])
                    quotes += 1
                    marks += ' → quote'
            preview = re.sub(r'<[^>]+>|\s+', ' ', content).strip()[:60]
            self.stdout.write(f'  create {label} {preview}…{marks}')
        return [created, skipped, quotes]

    # ------------------------------------------------------------- vocabulary
    def import_vocab(self, vocab, header, user, book, author):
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
            if VocabularyWord.objects.filter(user=user, book=book, word__iexact=word).exists():
                skipped += 1
                self.stdout.write(f"  skip   {v['id']:<7} {word} (already exists)")
                continue
            VocabularyWord.objects.create(
                user=user, book=book, book_title=book.title, book_author=author,
                word=word, definition=definition, context=context,
                page_number=parse_page(v.get('page')),
            )
            created += 1
            self.stdout.write(f"  create {v['id']:<7} {word}")
        return [created, skipped]
