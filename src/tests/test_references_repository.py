import unittest

from werkzeug.datastructures import MultiDict

from repositories.references_repository import (
    build_filter_conditions,
    prepare_authors,
    prepare_pages,
    prepare_reference_data,
)
from util import UserInputError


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


if __name__ == "__main__":
    unittest.main()
