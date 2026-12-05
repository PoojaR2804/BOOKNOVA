
from django.core.management.base import BaseCommand
from django.db import transaction
from books.models import Book


BOOK_MATCHES = {
    "Pride and Prejudice|Jane Austen": {
        "work": "OL66554W",
        "edition": "OL49198652M",
        "status": "unknown",
    },
    "Alice's Adventures in Wonderland|Lewis Carroll": {
        "work": "OL138052W",
        "edition": "OL63030665M",
        "status": "unknown",
    },
    "The Adventures of Sherlock Holmes|Arthur Conan Doyle": {
        "work": "OL262421W",
        "edition": "OL62576033M",
        "status": "unknown",
    },
    "The Picture of Dorian Gray|Oscar Wilde": {
        "work": "OL8193416W",
        "edition": "OL62694670M",
        "status": "unknown",
    },
    "The Time Machine|H. G. Wells": {
        "work": "OL52267W",
        "edition": "OL63162089M",
        "status": "unknown",
    },
    "Treasure Island|Robert Louis Stevenson": {
        "work": "OL24034W",
        "edition": "OL40895089M",
        "status": "unknown",
    },
    "Dracula|Bram Stoker": {
        "work": "OL85892W",
        "edition": "OL56646936M",
        "status": "unknown",
    },
    "Frankenstein|Mary Shelley": {
        "work": "OL34872997W",
        "edition": "OL48271400M",
        "status": "unknown",
    },
    "The Wonderful Wizard of Oz|L. Frank Baum": {
        "work": "OL18417W",
        "edition": "OL48350308M",
        "status": "unknown",
    },
}


class Command(BaseCommand):
    help = "Preview or synchronize verified Open Library metadata"

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Save metadata to the database",
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]

        books = Book.objects.all().order_by("id")
        updated = 0
        skipped = 0

        self.stdout.write(f"\nChecking {books.count()} books...\n")

        with transaction.atomic():
            for book in books:
                key = f"{book.title}|{book.author}"
                match = BOOK_MATCHES.get(key)

                if not match:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Skipped ID {book.id}: no verified match"
                        )
                    )
                    skipped += 1
                    continue

                self.stdout.write(
                    f"ID {book.id}: {book.title} -> "
                    f"{match['work']}"
                )

                if apply_changes:
                    book.open_library_work_key = (
                        f"/works/{match['work']}"
                    )
                    book.open_library_edition_key = match["edition"]
                    book.open_library_reading_status = match["status"]

                    book.save(update_fields=[
                        "open_library_work_key",
                        "open_library_edition_key",
                        "open_library_reading_status",
                    ])

                updated += 1

            if not apply_changes:
                transaction.set_rollback(True)

        if apply_changes:
            self.stdout.write(
                self.style.SUCCESS(
                    f"\nCompleted: {updated} updated, {skipped} skipped."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"\nDRY RUN: {updated} ready, {skipped} skipped. "
                    "No database changes made."
                )
            )
