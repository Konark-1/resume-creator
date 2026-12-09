#!/usr/bin/env python3
"""
Build an executive, ATS-safe HTML resume from a structured candidate profile JSON,
render it to A4 PDF via Playwright, and run fail-closed verification checks.

Usage:
    python build_and_render.py <profile.json> [output_prefix_or_pdf]
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from render_resume import render_html_to_pdf, verify_pdf  # noqa: E402

ARCHETYPE_DEFAULT_ORDER: Dict[str, List[str]] = {
    "fresher": ["summary", "education", "skills", "projects", "experience", "certifications", "achievements"],
    "early_career": ["summary", "skills", "experience", "projects", "education", "certifications", "achievements"],
    "gap_or_transition": ["summary", "skills", "experience", "projects", "education", "certifications", "achievements"],
    "mid_senior": ["summary", "experience", "skills", "projects", "education", "certifications", "achievements"],
    "executive": ["summary", "achievements", "experience", "skills", "projects", "education", "certifications"],
}

ARCHETYPE_DEFAULT_TITLES: Dict[str, Dict[str, str]] = {
    "gap_or_transition": {
        "experience": "Experience & Professional Timeline",
        "projects": "Key Transition Project",
    },
    "mid_senior": {
        "summary": "Executive Summary",
        "skills": "Core Competencies & Technical Stack",
        "experience": "Professional Experience",
        "projects": "Selected Initiatives",
    },
    "executive": {
        "summary": "Executive Profile",
        "achievements": "Career Highlights & Impact",
        "experience": "Leadership Experience",
        "skills": "Core Competencies",
    },
}

BASE_DEFAULT_TITLES: Dict[str, str] = {
    "summary": "Professional Summary",
    "skills": "Core Skills & Competencies",
    "experience": "Professional Experience",
    "projects": "Key Projects",
    "education": "Education",
    "certifications": "Certifications & Licenses",
    "achievements": "Key Achievements",
}

DENSITY_CSS: Dict[str, Dict[str, str]] = {
    "comfortable": {"pad": "11mm 14mm", "font": "9.2pt", "lh": "1.42", "sec_mt": "9pt", "ent_mb": "7pt"},
    "standard": {"pad": "9mm 12.5mm", "font": "8.75pt", "lh": "1.35", "sec_mt": "7pt", "ent_mb": "5.5pt"},
    "compact": {"pad": "8mm 11.5mm", "font": "8.5pt", "lh": "1.31", "sec_mt": "6pt", "ent_mb": "4.5pt"},
}


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def format_inline_emphasis(text: str) -> str:
    """Safely escape text while turning **bold** markers into <strong> tags."""
    parts = re.split(r"(\*\*[^*]+\*\*)", str(text or ""))
    out: List[str] = []
    for part in parts:
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(f"<strong>{esc(part[2:-2])}</strong>")
        else:
            out.append(esc(part))
    return "".join(out)


def render_section_header(title: str) -> str:
    return f'<div class="section-header">{esc(title)}</div>'


def render_bullets(bullets: List[str]) -> str:
    if not bullets:
        return ""
    lis = "\n".join(f"<li>{format_inline_emphasis(b)}</li>" for b in bullets if str(b).strip())
    return f'<ul class="bullets">\n{lis}\n</ul>'


def render_html(profile: Dict[str, Any]) -> str:
    meta = profile.get("meta", {})
    identity = profile["identity"]
    archetype = meta.get("archetype", "early_career")
    density_key = meta.get("density", "standard")
    d = DENSITY_CSS.get(density_key, DENSITY_CSS["standard"])
    accent = meta.get("accent_color", "#1E40AF")

    section_order = meta.get("section_order") or ARCHETYPE_DEFAULT_ORDER.get(
        archetype, ARCHETYPE_DEFAULT_ORDER["early_career"]
    )
    titles = dict(BASE_DEFAULT_TITLES)
    titles.update(ARCHETYPE_DEFAULT_TITLES.get(archetype, {}))
    titles.update(meta.get("section_titles", {}))

    contact_parts = [esc(p) for p in [identity.get("location"), identity.get("phone")] if p]
    if identity.get("email"):
        em = esc(identity["email"])
        contact_parts.append(f'<a href="mailto:{em}">{em}</a>')
    for link in identity.get("links", []):
        if link.get("label") and link.get("url"):
            contact_parts.append(
                f'<a href="{esc(link["url"])}" target="_blank">{esc(link["label"])}</a>'
            )
    contact_html = '<span class="sep">|</span>'.join(contact_parts)

    sections_html: List[str] = []
    for sec in section_order:
        if sec == "summary" and profile.get("summary"):
            sections_html.append(
                f"""<section class="section">
                    {render_section_header(titles["summary"])}
                    <p class="summary-text">{format_inline_emphasis(profile["summary"])}</p>
                </section>"""
            )
        elif sec == "skills" and profile.get("skills"):
            rows = []
            for row in profile["skills"]:
                items = row["items"]
                items_str = ", ".join(items) if isinstance(items, list) else str(items)
                rows.append(
                    f'<div class="skill-row"><span class="skill-category">{esc(row["category"])}:</span> {esc(items_str)}</div>'
                )
            sections_html.append(
                f"""<section class="section">
                    {render_section_header(titles["skills"])}
                    <div class="skills-list">{"".join(rows)}</div>
                </section>"""
            )
        elif sec == "experience" and profile.get("experience"):
            entries = []
            for exp in profile["experience"]:
                sub_parts = []
                if exp.get("organization"):
                    sub_parts.append(f'<span class="company">{esc(exp["organization"])}</span>')
                if exp.get("location"):
                    sub_parts.append(esc(exp["location"]))
                if exp.get("badge"):
                    sub_parts.append(esc(exp["badge"]))
                sub_link = exp.get("sub_link")
                if isinstance(sub_link, dict) and sub_link.get("label") and sub_link.get("url"):
                    sub_parts.append(
                        f'<a href="{esc(sub_link["url"])}" class="inline-link" target="_blank">{esc(sub_link["label"])}</a>'
                    )
                sub_html = (
                    f'<div class="entry-sub">{" &nbsp;|&nbsp; ".join(sub_parts)}</div>'
                    if sub_parts
                    else ""
                )
                entries.append(
                    f"""<div class="entry">
                        <div class="entry-top">
                            <span class="entry-title">{esc(exp["title"])}</span>
                            <span class="entry-meta">{esc(exp.get("dates", ""))}</span>
                        </div>
                        {sub_html}
                        {render_bullets(exp.get("bullets", []))}
                    </div>"""
                )
            sections_html.append(
                f"""<section class="section">
                    {render_section_header(titles["experience"])}
                    {"".join(entries)}
                </section>"""
            )
        elif sec == "projects" and profile.get("projects"):
            proj_entries = []
            for proj in profile["projects"]:
                title_text = esc(proj["title"])
                if proj.get("stack_or_subtitle"):
                    title_text += f' &nbsp;|&nbsp; {esc(proj["stack_or_subtitle"])}'
                right_html = ""
                if proj.get("url") and proj.get("url_label"):
                    right_html = (
                        f'<a href="{esc(proj["url"])}" class="project-link" target="_blank">{esc(proj["url_label"])}</a>'
                    )
                elif proj.get("dates"):
                    right_html = f'<span class="entry-meta">{esc(proj["dates"])}</span>'
                proj_entries.append(
                    f"""<div class="entry">
                        <div class="entry-top">
                            <span class="entry-title">{title_text}</span>
                            {right_html}
                        </div>
                        {render_bullets(proj.get("bullets", []))}
                    </div>"""
                )
            sections_html.append(
                f"""<section class="section">
                    {render_section_header(titles["projects"])}
                    {"".join(proj_entries)}
                </section>"""
            )
        elif sec == "education" and profile.get("education"):
            edu_rows = []
            for edu in profile["education"]:
                inst = f' — {esc(edu["institution"])}' if edu.get("institution") else ""
                det = f' ({esc(edu["details"])})' if edu.get("details") else ""
                edu_rows.append(
                    f"""<div class="edu-row">
                        <div><span class="edu-title">{esc(edu["degree"])}</span><span class="edu-inst">{inst}{det}</span></div>
                        <span class="edu-date">{esc(edu.get("dates", ""))}</span>
                    </div>"""
                )
            sections_html.append(
                f"""<section class="section">
                    {render_section_header(titles["education"])}
                    {"".join(edu_rows)}
                </section>"""
            )
        elif sec == "certifications" and profile.get("certifications"):
            cert_rows = []
            for cert in profile["certifications"]:
                issuer = f' — {esc(cert["issuer"])}' if cert.get("issuer") else ""
                det = f' ({esc(cert["details"])})' if cert.get("details") else ""
                cert_rows.append(
                    f"""<div class="edu-row">
                        <div><span class="edu-title">{esc(cert["name"])}</span><span class="edu-inst">{issuer}{det}</span></div>
                        <span class="edu-date">{esc(cert.get("dates", ""))}</span>
                    </div>"""
                )
            sections_html.append(
                f"""<section class="section">
                    {render_section_header(titles["certifications"])}
                    {"".join(cert_rows)}
                </section>"""
            )
        elif sec == "achievements" and profile.get("achievements"):
            sections_html.append(
                f"""<section class="section">
                    {render_section_header(titles["achievements"])}
                    {render_bullets(profile["achievements"])}
                </section>"""
            )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{esc(identity["full_name"])} - {esc(meta.get("target_role", "Resume"))}</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        * {{ margin: 0; padding: 0; box-sizing: border-box; }}

        @page {{ size: A4 portrait; margin: 0; }}

        html, body {{
            width: 210mm;
            background: #ffffff;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
            color: #1E293B;
            font-size: {d["font"]};
            line-height: {d["lh"]};
            -webkit-print-color-adjust: exact;
            print-color-adjust: exact;
        }}

        .resume-container {{
            width: 100%;
            padding: {d["pad"]};
            margin: 0 auto;
        }}

        .header {{
            margin-bottom: 6.5pt;
            border-bottom: 1.8pt solid #0F172A;
            padding-bottom: 5pt;
        }}

        .name {{
            font-size: 18pt;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #0F172A;
            line-height: 1.15;
            margin-bottom: 2pt;
        }}

        .role-title {{
            font-size: 9.4pt;
            font-weight: 600;
            color: {esc(accent)};
            margin-bottom: 3.5pt;
        }}

        .contact-bar {{
            font-size: 8.1pt;
            color: #475569;
            line-height: 1.35;
        }}

        .contact-bar a, .inline-link, .project-link {{
            color: {esc(accent)};
            text-decoration: none;
            font-weight: 600;
        }}

        .sep {{ color: #94A3B8; margin: 0 3.5pt; }}

        .section {{ margin-top: {d["sec_mt"]}; }}

        .section-header {{
            font-size: 8.8pt;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #0F172A;
            border-bottom: 1px solid #CBD5E1;
            padding-bottom: 1.5pt;
            margin-bottom: 4pt;
        }}

        .summary-text {{
            font-size: 8.7pt;
            line-height: 1.38;
            color: #334155;
        }}

        .skills-list {{ font-size: 8.6pt; line-height: 1.4; color: #334155; }}
        .skill-row {{ margin-bottom: 2pt; }}
        .skill-category {{ font-weight: 600; color: #0F172A; }}

        .entry {{ margin-bottom: {d["ent_mb"]}; page-break-inside: avoid; }}
        .entry:last-child {{ margin-bottom: 0; }}

        .entry-top {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 1.5pt;
            gap: 8pt;
        }}

        .entry-title {{ font-size: 9.15pt; font-weight: 700; color: #0F172A; }}
        .entry-meta {{ font-size: 8.3pt; font-weight: 600; color: #475569; white-space: nowrap; }}
        .entry-sub {{ font-size: 8.45pt; color: #475569; margin-bottom: 2.5pt; }}
        .company {{ font-weight: 600; color: {esc(accent)}; }}
        .project-link {{ font-size: 8.2pt; white-space: nowrap; }}

        .bullets {{ padding-left: 13pt; margin: 0; }}
        .bullets li {{ font-size: 8.6pt; line-height: 1.35; color: #334155; margin-bottom: 2pt; }}
        .bullets li:last-child {{ margin-bottom: 0; }}

        .edu-row {{
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            font-size: 8.6pt;
            line-height: 1.38;
            margin-bottom: 2pt;
            gap: 8pt;
        }}
        .edu-row:last-child {{ margin-bottom: 0; }}
        .edu-title {{ font-weight: 600; color: #0F172A; }}
        .edu-inst {{ color: #475569; }}
        .edu-date {{ font-size: 8.3pt; color: #64748B; white-space: nowrap; }}
    </style>
</head>
<body>
    <div class="resume-container">
        <header class="header">
            <h1 class="name">{esc(identity["full_name"])}</h1>
            <div class="role-title">{esc(identity["headline"])}</div>
            <div class="contact-bar">{contact_html}</div>
        </header>
        {"".join(sections_html)}
    </div>
</body>
</html>
"""


def audit_copy_conciseness(profile: Dict[str, Any]) -> List[str]:
    """Emit employer-POV warnings for verbose summaries or excessive bullet counts."""
    warnings: List[str] = []
    summary_words = len(str(profile.get("summary", "")).split())
    if summary_words > 65:
        warnings.append(f"Summary is {summary_words} words (recommended <= 55 words for 3-line scannability).")
    for idx, exp in enumerate(profile.get("experience", []), 1):
        bullets = exp.get("bullets", [])
        if len(bullets) > 5:
            warnings.append(f"Experience #{idx} ({exp.get('title')}) has {len(bullets)} bullets (max 5 recommended).")
        for b_idx, bullet in enumerate(bullets, 1):
            wc = len(str(bullet).split())
            if wc > 32:
                warnings.append(f"Experience #{idx} bullet {b_idx} is {wc} words (target <= 26 words / 1-2 lines).")
    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Build HTML + A4 PDF resume from structured profile JSON.")
    parser.add_argument("profile_json", type=Path, help="Path to structured candidate profile JSON")
    parser.add_argument("output_pdf", type=Path, nargs="?", default=None, help="Output PDF path")
    args = parser.parse_args()

    profile_path = args.profile_json.resolve()
    if not profile_path.exists():
        print(f"[ERROR] Profile JSON not found: {profile_path}", file=sys.stderr)
        return 2

    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    meta = profile.get("meta", {})
    max_pages = int(meta.get("max_pages", 1))
    full_name = profile["identity"]["full_name"]

    pdf_path = (args.output_pdf or profile_path.with_suffix(".pdf")).resolve()
    html_path = pdf_path.with_suffix(".html")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    html_content = render_html(profile)
    html_path.write_text(html_content, encoding="utf-8")
    print(f"HTML: {html_path}")

    for warn in audit_copy_conciseness(profile):
        print(f"[WARN] {warn}")

    render_html_to_pdf(html_path, pdf_path)
    return verify_pdf(pdf_path, max_pages=max_pages, expect_name=full_name)


if __name__ == "__main__":
    raise SystemExit(main())
