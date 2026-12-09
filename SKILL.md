---
name: tailored-resume-generator
description: >-
  Build, tailor, render, and ATS-verify executive HTML/PDF resumes for any candidate
  or career archetype (freshers, early-career, career-switchers, mid/senior ICs,
  managers). Starts with a structured interactive intake questionnaire to gather the
  user's real details, enforces structured JSON profile segregation, employer 6-second
  impact copywriting, domain keyword calibration, and automated A4 PDF verification.
  Use when creating a resume for yourself or someone else, tailoring to a JD, fixing
  gaps, or rendering ATS-ready PDFs.
---

# Tailored Resume Generator

Turn any candidate's real background and target role into a cleanly segregated `profile.json` dataset through an interactive intake questionnaire, then compile it into an executive, ATS-verified A4 PDF ready for immediate portal upload.

---

## 1. Trigger Conditions
- Creating a resume for **any** candidate profile (experienced, fresher, career-switcher, executive, sibling/client).
- Tailoring a resume to a target job description or domain track.
- Refactoring weak bullets, verbose summaries, timeline gaps, or ATS formatting failures.
- Compiling structured candidate JSON or HTML into verified A4 PDFs.

---

## 2. Four-Stage Pipeline (Mandatory Order)

### Stage 1: Interactive Candidate Questionnaire & Profile Segregation
**Blank-Slate Guarantee:** Never assume, infer, or reuse personal data from any workspace, memory, or prior candidate. Always collect real inputs from the user first.

1. **Run the Intake Questionnaire:**
   - Unless the user has already provided a complete `<candidate>_profile.json` or full resume details in their prompt, **stop and present the structured questionnaire** from [references/candidate-questionnaire.md](references/candidate-questionnaire.md) so the user can fill in their details:
     1. **Target Role & Career Stage:** target job title, optional JD/industry, `archetype` (`fresher` | `early_career` | `gap_or_transition` | `mid_senior` | `executive`), `max_pages` (`1` default; `2` only for `10+ YOE` / `executive`).
     2. **Contact & Identity:** full name, city/location, phone, email, and optional profile links (LinkedIn, GitHub, portfolio).
     3. **Work Experience / Internships:** role title, company, location, dates, 2–4 measurable responsibilities/outcomes, and any career gaps or structured upskilling.
     4. **Skills & Tools:** real technical/domain tools grouped by category.
     5. **Projects** *(if applicable)*: title, stack/subtitle, dates, link, outcome bullets.
     6. **Education & Credentials:** degrees, institutions, graduation dates, GPA (if strong/recent), certifications, awards.
     7. **Style Preferences (Optional):** accent color (default `#1E40AF`) and density (`comfortable` | `standard` | `compact`).
   - If the user provided a partial resume or partial answers, pre-fill only what they explicitly gave and **ask only the missing questionnaire items** before proceeding.
2. **Map to Schema:**
   - Inspect [assets/profile_schema.json](assets/profile_schema.json) (and [assets/sample_profile.json](assets/sample_profile.json) for a populated example).
   - Write the user's confirmed answers into a standalone `<candidate>_profile.json` with strictly segregated sections (`meta`, `identity`, `summary`, `skills`, `experience`, `projects`, `education`, `certifications`, `achievements`).

### Stage 2: Calibrate Archetype, Section Order & Domain Alignment
Read [archetypes-and-section-order.md](references/archetypes-and-section-order.md) and [domain-playbooks.md](references/domain-playbooks.md):
1. Let `meta.archetype` drive section order (e.g., `mid_senior` puts **Experience BEFORE Skills**; `fresher` puts **Education & Projects FIRST**; `gap_or_transition` places structured upskilling **chronologically inside Experience**).
2. Remove **flight-risk signals** conflicting with the target role.
3. Verify every project tool/tech claim against actual project documentation/code before writing.

### Stage 3: Employer-POV Copy Compression (6-Second Scan)
Read [employer-conversion-and-impact.md](references/employer-conversion-and-impact.md) and audit every word:
1. **Summary:** Strictly **3 lines max (40–55 words)**—zero AI clichés.
2. **Bullets:** **1–2 lines max (<= 26 words)** using `[Action Verb] + [Scope] + [Tools] + [Quantified Metric]`. Kill *"Responsible for"*, *"Helped with"*, *"Worked on"*.
3. Use `**bold**` markers sparingly around key numbers/outcomes inside bullets and summaries.

### Stage 4: Deterministic Build, A4 Render & Fail-Closed ATS Verification
Read [ats-formatting-and-layout.md](references/ats-formatting-and-layout.md) if customizing layout, then run:

```bash
python scripts/build_and_render.py <candidate_profile.json> <output.pdf>
```

*(For standalone HTML files without JSON, use [scripts/render_resume.py](scripts/render_resume.py).)*

If `[FAIL]` or `[WARN]` occurs:
- `Pages > max_pages` → tighten copy or set `meta.density: "compact"`.
- `ATS reading-order error` → never use CSS `float: right` on dates; `build_and_render.py` uses `flex` by default.
- Verbosity warnings → trim summary `<= 55` words and long bullets `<= 26` words, then re-run until `[PASS]`.

---

## 3. Strict Rules & Anti-Patterns
- ❌ NEVER reuse another candidate's projects, employers, schools, skills, or contact info.
- ❌ NEVER skip the intake questionnaire when required candidate details or metrics are missing.
- ❌ NEVER leave `[X]`, `TODO`, `TBD`, or fabricated metrics in any generated profile or PDF.
- ❌ NEVER force gap-framing sections (`Career Upskilling`) onto candidates with continuous work history.
- ❌ NEVER ship an unverified PDF without running `build_and_render.py` or `render_resume.py`.
- ✔️ ALWAYS gather real candidate data via the questionnaire, segregate it into schema-compliant JSON first, verify tools against truth, and deliver a `[PASS]` verified PDF.

---

## 4. Bundled Resources
- **Intake Questionnaire:** [references/candidate-questionnaire.md](references/candidate-questionnaire.md)
- **Structured Schema & Example:** [assets/profile_schema.json](assets/profile_schema.json), [assets/sample_profile.json](assets/sample_profile.json)
- **Builder & ATS PDF Renderer:** [scripts/build_and_render.py](scripts/build_and_render.py), [scripts/render_resume.py](scripts/render_resume.py)
- **Reference Playbooks:**
  - [references/employer-conversion-and-impact.md](references/employer-conversion-and-impact.md)
  - [references/archetypes-and-section-order.md](references/archetypes-and-section-order.md)
  - [references/domain-playbooks.md](references/domain-playbooks.md)
  - [references/ats-formatting-and-layout.md](references/ats-formatting-and-layout.md)
