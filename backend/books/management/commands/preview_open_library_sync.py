from django.core.management.base import BaseCommand
from django.db import transaction
from books.models import Book


# Manually verified Open Library selections
BOOK_MATCHES = {
    "Pride and Prejudice|Jane Austen": {
        "work": "OL66554W",
        "edition": "OL49198652M",
        "status": "readable",
    },
    "Alice's Adventures in Wonderland|Lewis Carroll": {
        "work": "OL138052W",
        "edition": "OL63030665M",
        "status": "readable",
    },
    "The Adventures of Sherlock Holmes|Arthur Conan Doyle": {
        "work": "OL262421W",
        "edition": "OL62576033M",
        "status": "readable",
    },
    "The Picture of Dorian Gray|Oscar Wilde": {
        "work": "OL8193416W",
        "edition": "OL62694670M",
        "status": "readable",
    },
    "The Time Machine|H. G. Wells": {
        "work": "OL52267W",
        "edition": "OL63162089M",
        "status": "readable",
    },
    "Treasure Island|Robert Louis Stevenson": {
        "work": "OL24034W",
        "edition": "OL40895089M",
        "status": "readable",
    },
    "Dracula|Bram Stoker": {
        "work": "OL85892W",
        "edition": "OL56646936M",
        "status": "readable",
    },
    "Frankenstein|Mary Shelley": {
        "work": "OL34872997W",
        "edition": "OL48271400M",
        "status": "borrow_required",
    },
    "The Wonderful Wizard of Oz|L. Frank Baum": {
        "work": "OL18417W",
        "edition": "OL48350308M",
        "status": "readable",
    },
}


class Command(BaseCommand):
    help = "Synchronize verified Open Library metadata to books"

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Save the selected metadata to PostgreSQL",
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]
        updated = 0
        skipped = 0

        with transaction.atomic():
            for book in Book.objects.all().order_by("id"):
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
                    f"{match['work']} ({match['status']})"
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
                    f"\nSynchronization completed: {updated} updated, "
                    f"{skipped} skipped."
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"\nDRY RUN: {updated} ready, {skipped} skipped. "
                    "Database unchanged. Use --apply to save."
                )
            )
