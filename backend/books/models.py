from django.db import models

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    price = models.IntegerField()
    image = models.URLField()

    viewLink = models.CharField(max_length=500)
    downloadLink = models.CharField(max_length=300)
    preview = models.TextField()
    pages = models.IntegerField()
    ratings = models.FloatField()
    aboutAuthor = models.TextField()

    # Open Library integration
    open_library_work_key = models.CharField(
        max_length=30,
        blank=True,
        default=""
    )

    open_library_edition_key = models.CharField(
        max_length=30,
        blank=True,
        default=""
    )

    open_library_reading_status = models.CharField(
        max_length=20,
        choices=[
            ("unknown", "Not checked"),
            ("readable", "Read online"),
            ("borrow_required", "Borrow required"),
            ("preview", "Preview available"),
            ("unavailable", "Not available"),
        ],
        default="unknown"
    )


    def __str__(self):
        return self.title