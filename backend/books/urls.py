from django.urls import path

from .views import (
    book_list,
    book_detail,
    open_library_search,
    open_library_availability,
)

urlpatterns = [
    path("books/", book_list, name="book-list"),

    path("books/<int:id>/", book_detail, name="book-detail"),

    path(
        "open-library/search/",
        open_library_search,
        name="open-library-search"
    ),

    path(
        "books/<int:id>/open-library-availability/",
        open_library_availability,
        name="open-library-availability"
    ),
]
