"""
Load a catalog made with `export_catalog` into a fresh database.

    python manage.py migrate
    python manage.py import_catalog                 # backend/fixtures/catalog.json.gz
    python manage.py import_catalog other_catalog.json.gz
    python manage.py createsuperuser        # or register in the app

Stops if the database already has books (use --force to load anyway; rows
with the same id are overwritten).
"""
import gzip
import json
from pathlib import Path

from django.core import serializers
from django.core.management.base import BaseCommand, CommandError
from django.core.management.color import no_style
from django.db import connection, transaction

from apps.books.management.commands.export_catalog import CATALOG_MODELS
from apps.books.models import Book

# committed snapshot, refreshed with: python manage.py export_catalog
DEFAULT_PATH = Path(__file__).resolve().parents[4] / 'fixtures' / 'catalog.json.gz'


class Command(BaseCommand):
    help = 'Load a book catalog exported with export_catalog'

    def add_arguments(self, parser):
        parser.add_argument('path', nargs='?', default=str(DEFAULT_PATH))
        parser.add_argument('--force', action='store_true',
                            help='Load even if the database already has books')

    def handle(self, *args, **opts):
        path = Path(opts['path']).expanduser()
        if not path.exists():
            raise CommandError(f'File not found: {path}')
        if Book.objects.exists() and not opts['force']:
            raise CommandError(f'The database already has {Book.objects.count()} books; '
                               'use --force to load anyway')

        opener = gzip.open if path.suffix == '.gz' else open
        with opener(path, 'rt', encoding='utf-8') as f:
            rows = json.load(f)

        counts = {}
        with transaction.atomic():
            for obj in serializers.deserialize('json', json.dumps(rows)):
                obj.save()  # raw save: no signals side effects, m2m set after
                name = type(obj.object).__name__
                counts[name] = counts.get(name, 0) + 1
            # ids came from the file: move the id counters past them
            with connection.cursor() as cursor:
                for sql in connection.ops.sequence_reset_sql(no_style(), CATALOG_MODELS):
                    cursor.execute(sql)

        for name, n in counts.items():
            self.stdout.write(f'  {name:<12} {n}')
        self.stdout.write(self.style.SUCCESS(f'Loaded {sum(counts.values())} rows from {path}'))
