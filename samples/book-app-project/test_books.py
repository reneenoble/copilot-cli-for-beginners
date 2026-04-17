import pytest
import json
import os
from books import Book, BookCollection, DATA_FILE


@pytest.fixture
def temp_data_file(tmp_path, monkeypatch):
    """Use a temporary data file for each test."""
    temp_file = tmp_path / "data.json"
    monkeypatch.setattr("books.DATA_FILE", str(temp_file))
    return temp_file


@pytest.fixture
def empty_collection(temp_data_file):
    """Provide an empty BookCollection."""
    return BookCollection()


@pytest.fixture
def sample_collection(temp_data_file):
    """Provide a BookCollection with sample books."""
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    collection.add_book("1984", "George Orwell", 1949)
    collection.add_book("Dune", "Frank Herbert", 1965)
    return collection


class TestBook:
    """Tests for the Book dataclass."""

    def test_book_creation(self):
        book = Book(title="Test Book", author="Test Author", year=2020)
        assert book.title == "Test Book"
        assert book.author == "Test Author"
        assert book.year == 2020
        assert book.read is False

    def test_book_creation_with_read_status(self):
        book = Book(title="Test", author="Author", year=2020, read=True)
        assert book.read is True


class TestAddBook:
    """Tests for BookCollection.add_book."""

    def test_add_book_happy_path(self, empty_collection):
        book = empty_collection.add_book("New Book", "New Author", 2023)
        
        assert book.title == "New Book"
        assert book.author == "New Author"
        assert book.year == 2023
        assert len(empty_collection.books) == 1

    def test_add_multiple_books(self, empty_collection):
        empty_collection.add_book("Book 1", "Author 1", 2020)
        empty_collection.add_book("Book 2", "Author 2", 2021)
        
        assert len(empty_collection.books) == 2

    def test_add_book_persists_to_file(self, empty_collection, temp_data_file):
        empty_collection.add_book("Persistent Book", "Author", 2023)
        
        with open(temp_data_file, "r") as f:
            data = json.load(f)
        
        assert len(data) == 1
        assert data[0]["title"] == "Persistent Book"

    @pytest.mark.parametrize("title,author,year", [
        ("", "Author", 2020),
        ("Title", "", 2020),
        ("Title", "Author", 0),
    ])
    def test_add_book_edge_cases(self, empty_collection, title, author, year):
        """Adding books with empty strings or zero year still works."""
        book = empty_collection.add_book(title, author, year)
        assert book.title == title
        assert book.author == author
        assert book.year == year


class TestRemoveBook:
    """Tests for BookCollection.remove_book."""

    def test_remove_existing_book(self, sample_collection):
        result = sample_collection.remove_book("The Hobbit")
        
        assert result is True
        assert len(sample_collection.books) == 2
        assert sample_collection.find_book_by_title("The Hobbit") is None

    def test_remove_nonexistent_book(self, sample_collection):
        result = sample_collection.remove_book("Nonexistent Book")
        
        assert result is False
        assert len(sample_collection.books) == 3

    def test_remove_book_case_insensitive(self, sample_collection):
        result = sample_collection.remove_book("the hobbit")
        
        assert result is True
        assert sample_collection.find_book_by_title("The Hobbit") is None

    def test_remove_from_empty_collection(self, empty_collection):
        result = empty_collection.remove_book("Any Book")
        
        assert result is False


class TestFindBookByTitle:
    """Tests for BookCollection.find_book_by_title."""

    def test_find_existing_book(self, sample_collection):
        book = sample_collection.find_book_by_title("1984")
        
        assert book is not None
        assert book.title == "1984"
        assert book.author == "George Orwell"

    def test_find_nonexistent_book(self, sample_collection):
        book = sample_collection.find_book_by_title("Not A Book")
        
        assert book is None

    def test_find_book_case_insensitive(self, sample_collection):
        book = sample_collection.find_book_by_title("THE HOBBIT")
        
        assert book is not None
        assert book.title == "The Hobbit"

    def test_find_in_empty_collection(self, empty_collection):
        book = empty_collection.find_book_by_title("Any Title")
        
        assert book is None

    @pytest.mark.parametrize("search_term", [
        "",
        "   ",
    ])
    def test_find_with_empty_input(self, sample_collection, search_term):
        book = sample_collection.find_book_by_title(search_term)
        assert book is None


class TestFindByAuthor:
    """Tests for BookCollection.find_by_author."""

    def test_find_by_author_single_match(self, sample_collection):
        books = sample_collection.find_by_author("George Orwell")
        
        assert len(books) == 1
        assert books[0].title == "1984"

    def test_find_by_author_multiple_matches(self, sample_collection):
        sample_collection.add_book("The Two Towers", "J.R.R. Tolkien", 1954)
        books = sample_collection.find_by_author("J.R.R. Tolkien")
        
        assert len(books) == 2

    def test_find_by_author_no_match(self, sample_collection):
        books = sample_collection.find_by_author("Unknown Author")
        
        assert len(books) == 0

    def test_find_by_author_case_insensitive(self, sample_collection):
        books = sample_collection.find_by_author("george orwell")
        
        assert len(books) == 1
        assert books[0].author == "George Orwell"

    def test_find_by_author_empty_collection(self, empty_collection):
        books = empty_collection.find_by_author("Any Author")
        
        assert len(books) == 0


class TestMarkAsRead:
    """Tests for BookCollection.mark_as_read."""

    def test_mark_existing_book_as_read(self, sample_collection):
        result = sample_collection.mark_as_read("Dune")
        
        assert result is True
        book = sample_collection.find_book_by_title("Dune")
        assert book.read is True

    def test_mark_nonexistent_book(self, sample_collection):
        result = sample_collection.mark_as_read("Nonexistent")
        
        assert result is False

    def test_mark_as_read_case_insensitive(self, sample_collection):
        result = sample_collection.mark_as_read("DUNE")
        
        assert result is True
        book = sample_collection.find_book_by_title("Dune")
        assert book.read is True

    def test_mark_already_read_book(self, sample_collection):
        sample_collection.mark_as_read("Dune")
        result = sample_collection.mark_as_read("Dune")
        
        assert result is True

    def test_mark_as_read_empty_collection(self, empty_collection):
        result = empty_collection.mark_as_read("Any Book")
        
        assert result is False


class TestListBooks:
    """Tests for BookCollection.list_books."""

    def test_list_books_with_data(self, sample_collection):
        books = sample_collection.list_books()
        
        assert len(books) == 3

    def test_list_books_empty_collection(self, empty_collection):
        books = empty_collection.list_books()
        
        assert len(books) == 0
        assert books == []


class TestLoadAndSaveBooks:
    """Tests for persistence (load_books and save_books)."""

    def test_load_from_nonexistent_file(self, temp_data_file):
        collection = BookCollection()
        
        assert len(collection.books) == 0

    def test_load_from_corrupted_file(self, temp_data_file, capsys):
        with open(temp_data_file, "w") as f:
            f.write("not valid json {{{")
        
        collection = BookCollection()
        captured = capsys.readouterr()
        
        assert len(collection.books) == 0
        assert "corrupted" in captured.out.lower()

    def test_persistence_across_instances(self, temp_data_file):
        collection1 = BookCollection()
        collection1.add_book("Persistent", "Author", 2020)
        
        collection2 = BookCollection()
        
        assert len(collection2.books) == 1
        assert collection2.books[0].title == "Persistent"
