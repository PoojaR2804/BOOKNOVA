
from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status

from .models import Book
from .serializers import BookSerializer

from .open_library import (
    search_open_library,
    get_open_library_edition,
    get_open_library_reading_access,
)


# Get all books
@api_view(["GET"])
def book_list(request):
    books = Book.objects.all()
    serializer = BookSerializer(books, many=True)
    return Response(serializer.data)


# Get single book details
@api_view(["GET"])
def book_detail(request, id):
    try:
        book = Book.objects.get(id=id)
    except Book.DoesNotExist:
        return Response(
            {"error": "Book not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = BookSerializer(book)
    return Response(serializer.data)


# Search books in Open Library
@api_view(["GET"])
def open_library_search(request):
    title = request.query_params.get("title", "").strip()
    author = request.query_params.get("author", "").strip()

    if not title or not author:
        return Response(
            {"error": "Both title and author are required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    result = search_open_library(title, author)

    if not result["success"]:
        return Response(
            {"error": result["error"]},
            status=status.HTTP_502_BAD_GATEWAY
        )

    return Response(
        result,
        status=status.HTTP_200_OK
    )


# Get Open Library edition information and reading availability
@api_view(["GET"])
def open_library_availability(request, id):
    try:
        book = Book.objects.get(id=id)
    except Book.DoesNotExist:
        return Response(
            {"error": "Book not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if not book.open_library_edition_key:
        return Response(
            {"error": "No Open Library edition is linked to this book."},
            status=status.HTTP_404_NOT_FOUND
        )

    # Retrieve edition metadata
    result = get_open_library_edition(
        book.open_library_edition_key
    )

    if not result["success"]:
        return Response(
            {"error": result["error"]},
            status=status.HTTP_502_BAD_GATEWAY
        )

    # Check actual reading access
    access_result = get_open_library_reading_access(
        book.open_library_edition_key
    )

    if not access_result["success"]:
        return Response(
            {"error": access_result["error"]},
            status=status.HTTP_502_BAD_GATEWAY
        )

    # Save reading status in PostgreSQL
    book.open_library_reading_status = access_result["reading_status"]
    book.save(update_fields=["open_library_reading_status"])

    return Response(
        {
            "book_id": book.id,
            "book_title": book.title,
            "edition": result,
            "access": access_result,
            "reading_status": book.open_library_reading_status,
        },
        status=status.HTTP_200_OK
    )
