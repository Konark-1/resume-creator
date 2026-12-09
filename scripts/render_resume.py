#!/usr/bin/env python3
"""
Render an HTML resume to an A4 PDF and run fail-closed ATS verification checks.

Usage:
    python render_resume.py <input.html> [output.pdf] [--max-pages 1] [--expect-name "FULL NAME"]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Tuple

from playwright.sync_api import sync_playwright

FORBIDDEN_PLACEHOLDERS = (
    "[X]",
    "[x]",
    "TODO",
    "TBD",
    "Lorem ipsum",
    "INSERT_",
)

DATE_PREFIX_RE = re.compile(
    r"^(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{4})\b",
    re.IGNORECASE,
)


def render_html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    """Render an HTML file to A4 portrait PDF via Playwright."""
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        try:
            page = browser.new_page()
            page.goto(html_path.as_uri(), wait_until="networkidle")
            page.pdf(
                path=str(pdf_path),
                format="A4",
                print_background=True,
                margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            )
        finally:
            browser.close()


def extract_pdf_text(pdf_path: Path) -> Tuple[int, str]:
    """Extract page count and text from PDF using pypdf or PyMuPDF."""
    try:
        import pypdf

        reader = pypdf.PdfReader(str(pdf_path))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        return len(reader.pages), text
    except ImportError:
        import fitz  # type: ignore

        doc = fitz.open(str(pdf_path))
        text = "\n".join(page.get_text() for page in doc)
        return len(doc), text


def verify_pdf(
    pdf_path: Path,
    max_pages: int = 1,
    expect_name: str | None = None,
) -> int:
    """Verify page budget, top-to-bottom ATS reading order, and zero placeholders."""
    pages, text = extract_pdf_text(pdf_path)
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    failures = []

    if pages > max_pages:
        failures.append(f"Page count {pages} exceeds max_pages={max_pages}.")

    if not lines:
        failures.append("Extracted PDF text is empty (non-ATS-readable image/vector PDF).")
    else:
        first_line = lines[0]
        if DATE_PREFIX_RE.match(first_line):
            failures.append(
                f"ATS reading-order error: first extracted line is a date ('{first_line}'). "
                "Replace CSS float:right with display:flex; justify-content:space-between."
            )
        if expect_name and not any(expect_name.lower() in ln.lower() for ln in lines[:3]):
            failures.append(
                f"Expected candidate name '{expect_name}' in top 3 extracted lines; "
                f"found: {lines[:3]}"
            )

    for token in FORBIDDEN_PLACEHOLDERS:
        if token in text:
            failures.append(f"Forbidden placeholder token found in PDF text: '{token}'")

    print(f"PDF: {pdf_path}")
    print(f"Size: {pdf_path.stat().st_size} bytes | Pages: {pages}")
    print("Top 5 extracted lines:")
    for ln in lines[:5]:
        print(f"  {ln}")

    if failures:
        print("\n[FAIL] Resume verification failed:")
        for err in failures:
            print(f"  - {err}")
        return 1

    print("\n[PASS] Resume passed all ATS, page-budget, and placeholder checks.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render HTML resume to A4 PDF and run ATS verification checks."
    )
    parser.add_argument("input_html", type=Path, help="Path to source HTML resume")
    parser.add_argument(
        "output_pdf",
        type=Path,
        nargs="?",
        default=None,
        help="Path to output PDF (defaults to <input_html>.pdf)",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=1,
        help="Maximum allowed pages (default: 1)",
    )
    parser.add_argument(
        "--expect-name",
        type=str,
        default=None,
        help="Candidate name expected within top 3 extracted PDF lines",
    )
    args = parser.parse_args()

    html_path = args.input_html.resolve()
    if not html_path.exists():
        print(f"[ERROR] Input HTML not found: {html_path}", file=sys.stderr)
        return 2

    pdf_path = (args.output_pdf or html_path.with_suffix(".pdf")).resolve()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    render_html_to_pdf(html_path, pdf_path)
    return verify_pdf(pdf_path, max_pages=args.max_pages, expect_name=args.expect_name)


if __name__ == "__main__":
    raise SystemExit(main())
