"""
Export the shared book catalog (books, authors, publishers, genres, groups)
without any user data, so another developer can start with a full library.

    python manage.py export_catalog                      # → backend/fixtures/catalog.json.gz
    python manage.py export_catalog -o ~/catalog.json.gz

The default file is committed, so a fresh clone can load it with
`import_catalog`. Re-run and commit it when the catalog has grown.

Left out on purpose: users and everything they own (shelves, notes, quotes,
vocabulary, reviews, e-books, points), Book DNA (built from user votes) and
"last modified by" (set to empty). Covers and author photos are external URLs,
so no media files are needed.
"""
import gzip
import json
from pathlib import Path

from django.core import serializers
from django.core.management.base import BaseCommand

from apps.books.models import AuthorGroup, Author, Publisher, Genre, Tag, BookGroup, Book

# order matters: referenced rows first
CATALOG_MODELS = [AuthorGroup, Author, Publisher, Genre, Tag, BookGroup, Book]
USER_FIELDS = ('last_modified_by',)


class Command(BaseCommand):
    help = 'Export the book catalog without user data (see import_catalog)'

    def add_arguments(self, parser):
        parser.add_argument('-o', '--output', default=str(
            Path(__file__).resolve().parents[4] / 'fixtures' / 'catalog.json.gz'))

    def handle(self, *args, **opts):
        rows = []
        for model in CATALOG_MODELS:
            data = json.loads(serializers.serialize('json', model.objects.order_by('pk')))
            for row in data:
                for field in USER_FIELDS:
                    if field in row['fields']:
                        row['fields'][field] = None
            rows.extend(data)
            self.stdout.write(f'  {model.__name__:<12} {len(data)}')

        path = Path(opts['output']).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        with gzip.open(path, 'wt', encoding='utf-8') as f:
            json.dump(rows, f, ensure_ascii=False)
        self.stdout.write(self.style.SUCCESS(
            f'Wrote {len(rows)} rows to {path} ({path.stat().st_size // 1024} KB)'))
