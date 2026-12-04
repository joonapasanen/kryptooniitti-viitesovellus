import unittest
from types import SimpleNamespace
from unittest.mock import patch

from werkzeug.datastructures import MultiDict

from repositories.references_repository import (
    build_filter_conditions,
    create_reference,
    get_references,
    prepare_authors,
    prepare_pages,
    prepare_reference_data,
    remove_reference,
    update_reference,
)
from util import UserInputError


def valid_book_form():
    return MultiDict([
        ("r_type", "book"),
        ("cite_key", "Lovelace1843"),
        ("author", "Ada Lovelace"),
        ("title", "Notes"),
        ("year", "1843"),
        ("publisher", "Example Press"),
    ])


class TestBuildFilterConditions(unittest.TestCase):
    def test_empty_filters_return_no_where_clause(self):
        self.assertEqual(build_filter_conditions({}), ("", {}))

    def test_filters_use_exact_and_partial_matches(self):
        where, parameters = build_filter_conditions({
            "r_type": "article",
            "year": "2024",
            "author": "Doe",
            "title": "Testing",
        })

        self.assertEqual(
            where,
            "WHERE r_type = :r_type AND year = :year "
            "AND author LIKE :author AND title LIKE :title ",
        )
        self.assertEqual(
            parameters,
            {
                "r_type": "article",
                "year": "2024",
                "author": "%Doe%",
                "title": "%Testing%",
            },
        )


class TestReferencePreparation(unittest.TestCase):
    def test_authors_are_trimmed_and_empty_values_ignored(self):
        authors = MultiDict([
            ("author", " Ada Lovelace "),
            ("author", ""),
            ("author", " Grace Hopper "),
        ])

        self.assertEqual(prepare_authors(authors), "Ada Lovelace and Grace Hopper")

    def test_authors_are_required(self):
        with self.assertRaises(UserInputError):
            prepare_authors(MultiDict([("author", "  ")]))

    def test_pages_require_both_values(self):
        with self.assertRaises(UserInputError):
            prepare_pages({"pages_start": "10", "pages_end": ""})

    def test_pages_are_joined_with_bibtex_range_separator(self):
        self.assertEqual(
            prepare_pages({"pages_start": "10", "pages_end": "20"}),
            "10--20",
        )

    def test_book_data_combines_authors_and_title(self):
        form = MultiDict([
            ("cite_key", "Lovelace1843"),
            ("author", "Ada Lovelace"),
            ("author", "Charles Babbage"),
            ("title", "Notes"),
            ("year", "1843"),
            ("publisher", "Example Press"),
        ])

        parameters = prepare_reference_data("book", form)

        self.assertEqual(parameters["author"], "Ada Lovelace and Charles Babbage")
        self.assertEqual(parameters["content"], "Ada Lovelace and Charles Babbage: Notes")
        self.assertEqual(parameters["r_type"], "book")
        self.assertEqual(parameters["publisher"], "Example Press")

    def test_invalid_reference_type_is_rejected(self):
        with self.assertRaises(UserInputError):
            prepare_reference_data("thesis", MultiDict([("year", "2024")]))

    def test_article_data_includes_page_range(self):
        form = MultiDict([
            ("author", "Ada Lovelace"),
            ("title", "Notes"),
            ("year", "1843"),
            ("pages_start", "10"),
            ("pages_end", "20"),
        ])

        parameters = prepare_reference_data("article", form)

        self.assertEqual(parameters["pages"], "10--20")

    def test_article_data_without_pages_uses_none(self):
        form = MultiDict([
            ("author", "Ada Lovelace"),
            ("title", "Notes"),
            ("year", "1843"),
        ])

        parameters = prepare_reference_data("article", form)

        self.assertIsNone(parameters["pages"])


class TestReferenceRepositoryOperations(unittest.TestCase):
    @patch("repositories.references_repository.db")
    def test_get_references_maps_database_rows(self, mock_db):
        mock_db.session.execute.return_value = [
            SimpleNamespace(
                id=1,
                cite_key="Lovelace1843",
                author="Ada Lovelace",
                content="Ada Lovelace: Notes",
                r_type="book",
                title="Notes",
                year=1843,
                publisher="Example Press",
                journal=None,
                booktitle=None,
                pages=None,
                volume=None,
            )
        ]

        references = get_references()

        self.assertEqual(len(references), 1)
        self.assertEqual(references[0].cite_key, "Lovelace1843")
        self.assertEqual(references[0].publisher, "Example Press")
        mock_db.session.execute.assert_called_once()

    @patch("repositories.references_repository.db")
    def test_create_reference_commits_prepared_data(self, mock_db):
        create_reference("book", valid_book_form())

        parameters = mock_db.session.execute.call_args.args[1]
        self.assertEqual(parameters["content"], "Ada Lovelace: Notes")
        self.assertEqual(parameters["r_type"], "book")
        mock_db.session.commit.assert_called_once()

    @patch("repositories.references_repository.db")
    def test_update_reference_commits_existing_reference(self, mock_db):
        mock_db.session.execute.return_value.rowcount = 1

        update_reference(7, valid_book_form())

        parameters = mock_db.session.execute.call_args.args[1]
        self.assertEqual(parameters["id"], 7)
        mock_db.session.commit.assert_called_once()
        mock_db.session.rollback.assert_not_called()

    @patch("repositories.references_repository.db")
    def test_update_reference_rolls_back_when_reference_is_missing(self, mock_db):
        mock_db.session.execute.return_value.rowcount = 0

        with self.assertRaisesRegex(UserInputError, "Reference not found"):
            update_reference(7, valid_book_form())

        mock_db.session.rollback.assert_called_once()
        mock_db.session.commit.assert_not_called()

    @patch("repositories.references_repository.db")
    def test_remove_reference_commits_deletion(self, mock_db):
        remove_reference(7)

        mock_db.session.execute.assert_called_once()
        self.assertEqual(
            mock_db.session.execute.call_args.args[1],
            {"id": 7},
        )
        mock_db.session.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
