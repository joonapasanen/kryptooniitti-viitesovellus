import re

import requests

from util import UserInputError

TYPES = {"journal-article": "article", "proceedings-article": "inproceedings", "book": "book"}


def fetch_doi(doi):
    doi = doi.strip().removeprefix("https://doi.org/")
    try:
        response = requests.get(f"https://api.crossref.org/works/{doi}", timeout=10)
        response.raise_for_status()
        data = response.json()["message"]
    except (requests.RequestException, ValueError, KeyError) as error:
        raise UserInputError("DOI not found") from error

    venue = (data.get("container-title") or [""])[0]
    return {
        "r_type": TYPES.get(data.get("type"), "article"),
        "authors": [
            f"{author.get('family', '')}, {author.get('given', '')}"
            for author in data.get("author", [])
        ][:10],
        "title": " ".join(re.sub(r"<[^>]+>", "", (data.get("title") or [""])[0]).split()),
        "year": data.get("issued", {}).get("date-parts", [[""]])[0][0],
        "journal": venue,
        "booktitle": venue,
        "publisher": data.get("publisher", ""),
    }
