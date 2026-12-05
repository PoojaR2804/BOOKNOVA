import { useParams, Link, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import api from "../services/api";
import "../styles/ReadBook.css";

function ReadBook() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [book, setBook] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    window.scrollTo(0, 0);

    const token = localStorage.getItem("access");

    if (!token) {
      navigate("/login", {
        state: {
          message: "🔒 Please login to read books.",
        },
      });
      return;
    }

    const fetchBookDetails = async () => {
      try {
        const res = await api.get(`/books/${id}/`);
        setBook(res.data);
        setError("");
      } catch (error) {
        console.error("Book details error:", error);
        setError("Unable to load book details. Please try again.");
      }
    };

    fetchBookDetails();
  }, [id, navigate]);

  if (error) {
    return (
      <h2 style={{ textAlign: "center", marginTop: "100px" }}>
        {error}
      </h2>
    );
  }

  if (!book) {
    return (
      <h2 style={{ textAlign: "center", marginTop: "100px" }}>
        Loading...
      </h2>
    );
  }

  // Local PDF path for downloading
  const downloadFile = book.downloadLink?.startsWith("/")
    ? book.downloadLink
    : `/${book.downloadLink}`;

  return (
    <div className="reader-page">

      {/* Back to Library */}
      <div className="reader-header">
        <Link to="/" className="back-btn">
          ← Back to Library
        </Link>
      </div>

      {/* Book Details */}
      <div className="book-info">
        <img
          src={book.image}
          alt={book.title}
          className="book-cover"
        />

        <div className="book-details">
          <h1>{book.title}</h1>
          <h3>Author: {book.author}</h3>

          <h4>About the Author</h4>
          <p>{book.aboutAuthor}</p>

          <p><strong>Category:</strong> {book.category}</p>
          <p><strong>Pages:</strong> {book.pages}</p>
          <p><strong>Language:</strong> English</p>
          <p><strong>Price:</strong> ₹{book.price}</p>
          <p><strong>Rating:</strong> ⭐ {book.ratings}</p>
        </div>
      </div>

      {/* Reading Section */}
      <div className="reader-box">

        <h2>📖 Read Online</h2>

        {/* Book Preview */}
        <pre className="book-preview">
          {book.preview}
        </pre>

        <p className="preview-note">
          Click below to read the complete book online.
        </p>

        {/* Read Online - Project Gutenberg */}
        {book.viewLink && (
          <a
            href={book.viewLink}
            target="_blank"
            rel="noopener noreferrer"
            className="read-online-btn"
          >
            📖 Read Online
          </a>
        )}

        {/* Download PDF - Local File */}
        <div className="book-actions">
          {book.downloadLink && (
            <a
              href={downloadFile}
              download={`${book.title}.pdf`}
              className="download-btn"
            >
              ⬇ Download PDF
            </a>
          )}
        </div>

      </div>
    </div>
  );
}

export default ReadBook;
