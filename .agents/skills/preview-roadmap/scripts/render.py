# /// script
# requires-python = ">=3.10"
# dependencies = ["jinja2==3.1.6", "markdown-it-py[linkify]==3.0.0"]
# ///
"""Render a reconciled roadmap JSON file as a standalone HTML preview."""

import argparse
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markdown_it import MarkdownIt
from markupsafe import Markup

PILLAR_KEYS = {
    "🏔️ Future-ready content management": "future-ready-content-management",
    "🪢 Deep integrations and customizations": "deep-integrations-and-customizations",
    "🛠️ DX for humans with AI": "dx-for-humans-with-ai",
    "🌳 How we build Wagtail": "how-we-build-wagtail",
    "🏗️ Enabling capabilities": "enabling-capabilities",
    "🪴 Maintenance": "maintenance",
    "Other": "other",
}


def check_url(value):
    parts = urlsplit(value)
    if parts.scheme not in {"https", "http"} or not parts.hostname:
        raise ValueError(f"Expected an HTTP or HTTPS source URL: {value!r}")


def render(data):
    number = data["rfc"]
    if type(number) is not int or number < 1:
        raise ValueError("rfc must be a positive integer")
    title_id = f"wagtail-roadmap-preview-rfc-{number}"
    ids = {"main", title_id}

    def check_id(value):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", value) or value in ids:
            raise ValueError(f"Invalid or duplicate fragment ID: {value!r}")
        ids.add(value)

    check_url(data["rfc_url"])
    sections = []
    for source in data["sections"]:
        section = {**source, "id": source["id"].replace(".", "-")}
        sections.append(section)
        check_id(section["id"])
        for card in section["items"]:
            check_id(card["id"])
            check_url(card["url"])
            if card["size"] not in {"XS", "S", "M", "L", "XL", "TBC"}:
                raise ValueError(f"Unknown size on {card['id']}")
            if type(card["new"]) is not bool or card["pillar"] not in PILLAR_KEYS:
                raise ValueError(f"Invalid new flag or pillar on {card['id']}")

    environment = Environment(
        loader=FileSystemLoader(Path(__file__).resolve().parents[1] / "assets"),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    markdown = MarkdownIt("commonmark", {"html": False, "linkify": True}).enable(
        "linkify"
    )
    environment.filters["inline_markdown"] = lambda text: Markup(
        markdown.renderInline(text)
    )
    return environment.get_template("report.html").render(
        rfc_url=data["rfc_url"],
        sections=sections,
        generated_on=date.today(),
        pillar_keys=PILLAR_KEYS,
        title_id=title_id,
        title=f"Wagtail roadmap preview: RFC {number}",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("Choose a separate output file")
    try:
        html = render(json.loads(args.input.read_text(encoding="utf-8")))
    except (ValueError, TypeError, KeyError) as error:
        parser.error(str(error))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
