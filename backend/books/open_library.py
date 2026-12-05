
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


OPEN_LIBRARY_SEARCH_URL = "https://openlibrary.org/search.json"


def search_open_library(title, author):
    """
    Search Open Library using a book title and author.
    Returns matching book information without changing the database.
    """

    params = {
        "title": title,
        "author": author,
        "fields": (
            "key,title,author_name,edition_key,cover_i,"
            "ebook_access,has_fulltext,public_scan"
        ),
        "limit": 10,
    }

    url = f"{OPEN_LIBRARY_SEARCH_URL}?{urlencode(params)}"

    request = Request(
        url,
        headers={"User-Agent": "BookNova/1.0"}
    )

    try:
        with urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = []

        for book in data.get("docs", []):
            result_title = book.get("title", "").strip()
            authors = book.get("author_name", [])

            # Check exact title match
            exact_match = (
                result_title.casefold() == title.strip().casefold()
            )

            # Check exact author match
            author_match = any(
                result_author.strip().casefold() == author.strip().casefold()
                for result_author in authors
            )

            results.append({
                "title": result_title,
                "authors": authors,
                "work_key": book.get("key", ""),
                "edition_key": (
                    book.get("edition_key", [""])[0]
                    if book.get("edition_key")
                    else ""
                ),
                "cover_id": book.get("cover_i"),
                "ebook_access": book.get("ebook_access", ""),
                "has_fulltext": book.get("has_fulltext", False),
                "public_scan": book.get("public_scan", False),
                "exact_match": exact_match,
                "author_match": author_match,
            })

        return {
            "success": True,
            "results": results,
        }

    except HTTPError as error:
        return {
            "success": False,
            "error": f"Open Library returned HTTP {error.code}",
        }

    except URLError as error:
        return {
            "success": False,
            "error": f"Connection error: {error.reason}",
        }

    except (TimeoutError, json.JSONDecodeError) as error:
        return {
            "success": False,
            "error": f"Request timed out or invalid JSON: {error}",
        }
def get_open_library_edition(edition_key):
    """
    Retrieve metadata for a specific Open Library edition.
    Does not modify the database.
    """

    if not edition_key:
        return {
            "success": False,
            "error": "No Open Library edition key found."
        }

    edition_key = edition_key.strip().replace("/books/", "")

    if not edition_key.startswith("OL") or not edition_key.endswith("M"):
        return {
            "success": False,
            "error": "Invalid Open Library edition key."
        }

    url = f"https://openlibrary.org/books/{edition_key}.json"

    request = Request(
        url,
        headers={"User-Agent": "BookNova/1.0"}
    )

    try:
        with urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))

        return {
            "success": True,
            "edition_key": edition_key,
            "title": data.get("title", ""),
            "publishers": data.get("publishers", []),
            "publish_date": data.get("publish_date", ""),
            "number_of_pages": data.get("number_of_pages"),
            "open_library_url": url.replace(".json", ""),
        }

    except HTTPError as error:
        return {
            "success": False,
            "error": f"Open Library returned HTTP {error.code}"
        }

    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        return {
            "success": False,
            "error": f"Unable to retrieve edition: {error}"
        }


    
def get_open_library_reading_access(edition_key):
    """
    Check reading access for a specific Open Library edition.
    Does not modify the database.
    """

    if not edition_key:
        return {
            "success": False,
            "error": "No edition key provided."
        }

    edition_key = edition_key.strip().replace("/books/", "")

    if not edition_key.startswith("OL") or not edition_key.endswith("M"):
        return {
            "success": False,
            "error": "Invalid Open Library edition key."
        }

    params = urlencode({
        "q": f"edition_key:{edition_key}",
        "fields": "key,title,edition_key,ebook_access,has_fulltext,public_scan",
        "limit": 10,
    })

    url = f"{OPEN_LIBRARY_SEARCH_URL}?{params}"

    request = Request(
        url,
        headers={"User-Agent": "BookNova/1.0"}
    )

    try:
        with urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))

        for book in data.get("docs", []):
            if edition_key not in book.get("edition_key", []):
                continue

            access = book.get("ebook_access", "unknown")

            status_map = {
                "public": "readable",
                "borrowable": "borrow_required",
                "no_ebook": "unavailable",
                "printdisabled": "unavailable",
            }

            return {
                "success": True,
                "edition_key": edition_key,
                "ebook_access": access,
                "reading_status": status_map.get(access, "unknown"),
                "has_fulltext": book.get("has_fulltext", False),
                "public_scan": book.get("public_scan", False),
            }

        return {
            "success": True,
            "edition_key": edition_key,
            "ebook_access": "unknown",
            "reading_status": "unknown",
            "message": "No matching access information found."
        }

    except HTTPError as error:
        return {
            "success": False,
            "error": f"Open Library returned HTTP {error.code}"
        }

    except URLError as error:
        return {
            "success": False,
            "error": f"Connection error: {error.reason}"
        }

    except (TimeoutError, json.JSONDecodeError) as error:
        return {
            "success": False,
            "error": f"Request timed out or invalid JSON: {error}"
        }
