# Resume Creator (`tailored-resume-generator` Agent Skill)

An open `SKILL.md` agent skill and deterministic Python builder for creating **ATS-verified, single-page A4 executive PDF resumes** from structured candidate JSON profiles.

## Features
- **Interactive Intake Questionnaire (`references/candidate-questionnaire.md`):** Guides the agent to collect the user's real background, target role, experience, skills, projects, and education via a structured questionnaire—never assuming or reusing anyone else's data.
- **Structured Profile Segregation (`assets/profile_schema.json`):** Separates candidate identity, summary, categorized skills, experience, projects, education, and credentials cleanly so multiple candidates or role tracks never cross-contaminate.
- **Archetype-Driven Section Ordering:** Automatically adapts layout order for `fresher`, `early_career`, `gap_or_transition`, `mid_senior`, and `executive` profiles.
- **6-Second Employer Impact Standard:** Enforces concise 3-line summaries, 1–2 line quantified bullets, domain keyword playbooks, and zero AI filler.
- **Fail-Closed ATS PDF Verification:** Uses Playwright + `pypdf` to verify `Pages <= max_pages`, clean top-to-bottom text extraction order (no `float: right` date scrambling), and zero leftover `[X]`/`TODO` placeholders.

## Quick Start

```bash
pip install -r requirements.txt
playwright install chromium  # or use system Chrome automatically

python scripts/build_and_render.py assets/sample_profile.json output/sample_resume.pdf
```

For standalone HTML files:
```bash
python scripts/render_resume.py path/to/resume.html path/to/resume.pdf --max-pages 1 --expect-name "FULL NAME"
```

## Install as an Agent Skill
Copy this folder into your global or project skills directory:
- **Global:** `~/.gemini/config/skills/tailored-resume-generator/`
- **Workspace:** `.agents/skills/tailored-resume-generator/`

## Structure
- `SKILL.md` — Master 4-stage execution workflow
- `references/candidate-questionnaire.md` — Interactive intake questionnaire for collecting candidate details
- `assets/profile_schema.json` & `assets/sample_profile.json` — Structured JSON schema and example
- `scripts/build_and_render.py` & `scripts/render_resume.py` — Deterministic HTML builder + A4 PDF ATS verifier
- `references/` — Employer conversion, archetype ordering, domain playbooks, and ATS CSS standards
