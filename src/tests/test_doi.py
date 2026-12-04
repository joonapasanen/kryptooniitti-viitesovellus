import unittest
from unittest.mock import MagicMock, patch

import requests

from doi import fetch_doi
from util import UserInputError

CROSSREF_ARTICLE = {
    "message": {
        "type": "journal-article",
        "title": ["Structured Programming with\n   <i>go to</i>\n   Statements"],
        "author": [{"family": "Knuth", "given": "Donald"}],
        "issued": {"date-parts": [[1974, 12]]},
        "container-title": ["ACM Computing Surveys"],
        "publisher": "ACM",
    }
}


class TestFetchDoi(unittest.TestCase):
    @patch("doi.requests.get")
    def test_article_is_parsed(self, mock_get):
        mock_get.return_value = MagicMock(json=lambda: CROSSREF_ARTICLE)

        data = fetch_doi(" https://doi.org/10.1145/356635.356640 ")

        mock_get.assert_called_once_with(
            "https://api.crossref.org/works/10.1145/356635.356640", timeout=10
        )
        self.assertEqual(data["r_type"], "article")
        self.assertEqual(data["authors"], ["Knuth, Donald"])
        self.assertEqual(data["title"], "Structured Programming with go to Statements")
        self.assertEqual(data["year"], 1974)
        self.assertEqual(data["journal"], "ACM Computing Surveys")

    @patch("doi.requests.get")
    def test_unknown_doi_raises_error(self, mock_get):
        mock_get.return_value.raise_for_status.side_effect = requests.HTTPError()

        with self.assertRaisesRegex(UserInputError, "DOI not found"):
            fetch_doi("10.0000/missing")
