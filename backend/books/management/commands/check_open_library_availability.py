
from django.core.management.base import BaseCommand
from books.models import Book
from books.open_library import get_open_library_reading_access


class Command(BaseCommand):
    help = "Check Open Library reading availability for all linked books"

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Save reading availability statuses to the database"
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]

        books = Book.objects.exclude(
            open_library_edition_key=""
        ).exclude(
            open_library_edition_key__isnull=True
        )

        total = books.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"\nChecking Open Library availability for {total} books...\n"
            )
        )

        counts = {
            "readable": 0,
            "borrow_required": 0,
            "preview": 0,
            "unavailable": 0,
            "unknown": 0,
            "errors": 0,
        }

        for book in books:
            self.stdout.write(
                f"Checking: {book.title}"
            )

            result = get_open_library_reading_access(
                book.open_library_edition_key
            )

            if not result["success"]:
                counts["errors"] += 1

                self.stdout.write(
                    self.style.ERROR(
                        f"  Error: {result['error']}"
                    )
                )
                continue

            reading_status = result.get(
                "reading_status", "unknown"
            )

            if reading_status not in counts:
                reading_status = "unknown"

            counts[reading_status] += 1

            if apply_changes:
                book.open_library_reading_status = reading_status
                book.save(
                    update_fields=["open_library_reading_status"]
                )

            self.stdout.write(
                f"  Access: {result.get('ebook_access', 'unknown')}"
            )

            self.stdout.write(
                f"  Reading status: {reading_status}"
            )

            if not apply_changes:
                self.stdout.write(
                    self.style.WARNING("  Preview only - not saved")
                )

            self.stdout.write("")

        self.stdout.write("\n========== AVAILABILITY SUMMARY ==========")

        for status_name, count in counts.items():
            self.stdout.write(
                f"{status_name}: {count}"
            )

        self.stdout.write(
            f"\nTotal books checked: {total}"
        )

        if apply_changes:
            self.stdout.write(
                self.style.SUCCESS(
                    "\nReading availability saved successfully!"
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    "\nPreview completed. No database changes made."
                    "\nRun again with --apply to save the results."
                )
            )
