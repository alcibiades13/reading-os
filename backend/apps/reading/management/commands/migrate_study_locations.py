"""
One-off: move "where in the book" information out of the free-text
`reference` / `chapter` fields into the structured location fields
(part / chapter / section, see apps/reading/structure.py).

    python manage.py migrate_study_locations --dry-run
    python manage.py migrate_study_locations

What it does, per book:
  * sets the book's study structure (--prolog / --bible / --lestvica ids)
  * calendar (Prolog): chapter "11-14" → part 11, chapter 14; a bare day
    ("19") gets its month from the neighbouring pages; section words in
    the reference (беседа, расуђивање …) → section; the rest stays as themes
  * bible: book names in the reference ("Матеј") → part "mt"
  * chapters (Lestvica): "Поука 3" in the reference is dropped (it is the chapter)
  * vocabulary / quotes without a chapter get it from the notes on the same page
  * "General" references are cleared
Entries whose location can't be worked out are listed, not guessed.
"""
import re

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.books.models import Book
from apps.reading import structure as st
from apps.reading.models import Quote, VocabularyWord
from apps.reading.models_study import StudyNote

BIBLE_ALIASES = {
    'матеј': 'mt', 'марко': 'mk', 'лука': 'lk', 'јован': 'jn',
    # full names only: short forms ("Суд", "Јов") collide with ordinary theme words
    **{name.lower(): key for key, name, _ in st.BIBLE_BOOKS},
}


def norm_theme(token):
    token = token.strip()
    return token[:1].upper() + token[1:].lower() if token.isupper() else token[:1].upper() + token[1:]


class Command(BaseCommand):
    help = 'Move book locations out of reference/chapter into structured fields'

    def add_arguments(self, parser):
        parser.add_argument('--prolog', type=int, default=14)
        parser.add_argument('--bible', type=int, default=16)
        parser.add_argument('--lestvica', type=int, default=871)
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **opts):
        plan = [
            (opts['prolog'], {'preset': 'calendar'}),
            (opts['bible'], {'preset': 'bible'}),
            (opts['lestvica'], {'preset': 'chapters', 'chapter_label': 'Поука'}),
        ]
        self.unresolved = []
        with transaction.atomic():
            for book_id, raw in plan:
                book = Book.objects.filter(pk=book_id).first()
                if not book:
                    self.stdout.write(self.style.WARNING(f'Book #{book_id} not found, skipped'))
                    continue
                book.study_structure = raw
                book.save(update_fields=['study_structure'])
                self.stdout.write(self.style.MIGRATE_HEADING(f'\n#{book.id} {book.title} → {raw}'))
                self.migrate_book(book, st.resolve(book))
            if opts['dry_run']:
                transaction.set_rollback(True)

        if self.unresolved:
            self.stdout.write(self.style.WARNING('\nNot resolved (left as they were):'))
            for line in self.unresolved:
                self.stdout.write(f'  {line}')
        self.stdout.write(self.style.SUCCESS(
            f'\n{"[DRY RUN] " if opts["dry_run"] else ""}Done.'))

    # ------------------------------------------------------------------
    def migrate_book(self, book, s):
        preset = s['preset']
        sections = {x.lower(): x for x in s['sections']}
        notes = list(StudyNote.objects.filter(book=book))
        # page → (part, chapter) from entries that are unambiguous
        page_map = []

        for n in notes:
            part, chapter = n.part, (n.chapter or '').strip()
            section = n.section
            themes = []
            for token in [t.strip() for t in (n.reference or '').split(',') if t.strip()]:
                low = token.lower()
                if low == 'general':
                    continue
                if low in sections and not section:
                    section = sections[low]
                    continue
                if preset == 'bible' and low in BIBLE_ALIASES and not part:
                    part = BIBLE_ALIASES[low]
                    continue
                if preset == 'chapters' and re.fullmatch(rf'{re.escape(s["chapter_label"].lower())}\s+{re.escape(chapter)}', low):
                    continue
                themes.append(norm_theme(token))
            if preset == 'calendar':
                part, chapter = self.split_calendar(part, chapter)
            n._new = dict(part=part, chapter=chapter, section=section, reference=', '.join(themes))
            if n.page_number and chapter and (part or preset != 'calendar'):
                page_map.append((n.page_number, part, chapter))

        page_map.sort()
        for n in notes:
            new = n._new
            if preset in ('calendar', 'bible') and not new['part'] and new['chapter']:
                guess = self.from_neighbours(page_map, n.page_number)
                if guess:
                    new['part'] = guess[0]
                    self.stdout.write(f'  infer  note #{n.id}: p.{n.page_number} ch.{n.chapter} → part {guess[0]}')
                else:
                    self.unresolved.append(f'#{book.id} note #{n.id} p.{n.page_number} chapter="{n.chapter}"')
            self.save(n, new, f'note #{n.id}', old=f'ref="{n.reference}" ch="{n.chapter}"')

        for model, label in ((Quote, 'quote'), (VocabularyWord, 'word')):
            for obj in model.objects.filter(book=book):
                part, chapter = obj.part, (obj.chapter or '').strip()
                if preset == 'calendar':
                    part, chapter = self.split_calendar(part, chapter)
                if not chapter or (preset in ('calendar', 'bible') and not part):
                    guess = self.from_page(page_map, obj.page_number)
                    if guess:
                        part, chapter = part or guess[0], chapter or guess[1]
                    else:
                        self.unresolved.append(f'#{book.id} {label} #{obj.id} p.{obj.page_number} chapter="{obj.chapter}"')
                        continue
                self.save(obj, dict(part=part, chapter=chapter), f'{label} #{obj.id}',
                          old=f'ch="{obj.chapter}" p.{obj.page_number}')

    @staticmethod
    def split_calendar(part, chapter):
        m = re.fullmatch(r'(\d{1,2})-(\d{1,2})', chapter or '')
        if m:
            return m.group(1), m.group(2)
        return part, chapter

    @staticmethod
    def from_neighbours(page_map, page):
        """Part of the entries just before and after this page, if they agree."""
        if not page:
            return None
        before = [e for e in page_map if e[0] <= page and e[1]]
        after = [e for e in page_map if e[0] >= page and e[1]]
        if before and after and before[-1][1] == after[0][1]:
            return before[-1][1], None
        parts = {e[1] for e in page_map if e[1]}
        if len(parts) == 1:  # every located entry is in the same part
            return parts.pop(), None
        return None

    @staticmethod
    def from_page(page_map, page):
        """Location of the notes on the same page (or the last one before it)."""
        if not page:
            return None
        same = {(p, c) for pg, p, c in page_map if pg == page}
        if len(same) == 1:
            return same.pop()
        if same:
            return None
        before = [e for e in page_map if e[0] < page]
        after = [e for e in page_map if e[0] > page]
        if before and after and before[-1][1:] == after[0][1:]:
            return before[-1][1:]
        return None

    def save(self, obj, new, label, old):
        changed = {k: v for k, v in new.items() if getattr(obj, k) != v}
        for k, v in new.items():
            setattr(obj, k, v)
        st.apply_position(obj)
        changed['position'] = obj.position
        type(obj).objects.filter(pk=obj.pk).update(**changed)
        shown = {k: v for k, v in changed.items() if k != 'position'}
        if shown:
            self.stdout.write(f'  {label:<12} {old:<55} → {shown}')
