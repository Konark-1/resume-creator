# Domain Calibration Playbooks & Tech-Stack Truth Gate

A strong resume speaks the exact operational dialect of the hiring manager's domain while eliminating flight-risk signals and fabricated tools.

---

## 1. Domain Calibration Matrix

Pick the target track matching the candidate's real goal and calibrate title, summary, skills, and bullet vocabulary accordingly:

### Track 1: Software Engineering / Backend / Frontend / DevOps
- **Employer Focus:** Production architecture, latency/throughput, reliability, test coverage, CI/CD, scale (RPS, DAU, DB query optimization).
- **Priority Keywords:** System Design, REST/GraphQL APIs, TypeScript/Python/Go/Java, PostgreSQL/MongoDB/Redis, Docker/Kubernetes, AWS/GCP, Unit/E2E Testing, Observability.
- **Flight-Risk / Anti-Pattern:** Listing 25 random beginner tutorials or tutorial clones without deployment/test/scale context.

### Track 2: Data Analytics / Business Intelligence / Data Science
- **Employer Focus:** Business decisions driven by data, pipeline reliability, SQL fluency, dashboard adoption, revenue/cost impact.
- **Priority Keywords:** SQL (CTEs, Window Functions, Joins), Power BI / Tableau / Looker (DAX, Star Schema, Data Modeling), Python (Pandas, NumPy), A/B Testing, Cohort / Funnel / RFM Analysis, ETL.
- **Anti-Pattern:** Overclaiming ML/AI "deep learning" for standard Excel/BI reporting roles.

### Track 3: Operations / MIS / Supply Chain / Healthcare & Insurance Ops
- **Employer Focus:** Accuracy, SLA & TAT governance, exception handling, daily/weekly reporting cadence, process standardization, throughput.
- **Priority Keywords:** Daily/Weekly/Monthly MIS, Multi-Source Data Consolidation, Report Automation, Advanced Excel (XLOOKUP, VLOOKUP, INDEX/MATCH, SUMIFS, Pivot Tables, Power Query), Google Sheets, SQL, Power BI, Root Cause Analysis (RCA), SOP Compliance, SLA/TAT Governance, Queue & Exception Management.
- **Flight-Risk Alert:** Strip *"Full-Stack Web Developer"*, *"AI Engineer"*, or *"Freelance App Builder"* phrasing—Operations managers reject candidates who look like they will leave for a coding job in 3 months.

### Track 4: Product / Program / Project Management
- **Employer Focus:** Cross-functional alignment, roadmap prioritization, delivery velocity, adoption/retention metrics, stakeholder management.
- **Priority Keywords:** PRDs, User Research, Funnel & Retention Metrics, Agile/Scrum, GTM Execution, Risk & Dependency Management, KPI Ownership, Cross-Functional Leadership.
- **Anti-Pattern:** Writing ticket-taker descriptions ("Attended standups and updated Jira") instead of product/business outcomes.

### Track 5: Finance / Accounting / FP&A / Commercial Analysis
- **Employer Focus:** Audit precision, reconciliation integrity, variance explanation, statutory compliance, budgeting/forecasting accuracy.
- **Priority Keywords:** Financial Modeling, P&L & Variance Analysis, Budgeting & Forecasting, General Ledger / AP / AR Reconciliation, GST / TDS / Statutory Compliance, ERP (SAP, Oracle, Tally), Advanced Excel.
- **Anti-Pattern:** Blending Financial/Statutory Accounting terminology into non-finance Operations/MIS resumes unless targeting Finance roles.

### Track 6: Sales / Business Development / Growth / Marketing
- **Employer Focus:** Pipeline generation, quota attainment, CAC/LTV, conversion rates, deal size, retention/upsell.
- **Priority Keywords:** Quota Attainment (%), Pipeline Generation, Enterprise / B2B Sales, CRM (Salesforce, HubSpot), Lead Qualification, CAC / ROAS / LTV, Negotiation, Account Management.
- **Anti-Pattern:** Describing outreach activity ("Sent emails and made calls") without pipeline or revenue outcomes.

---

## 2. Fail-Closed Truthfulness & Candidate Segregation Rules

1. **Strict Candidate Data Isolation:** Never reuse another person's projects, metrics, employers, schools, or contact headers. Always build from the current candidate's segregated `profile.json`.
2. **Verify Project Tooling Before Claiming:** Read the project's actual README/source or confirm with the candidate before writing tool tags on a project entry (e.g., never attach `Excel, Power BI` to a MongoDB + web dashboard project, or `Kubernetes` to a static site).
3. **Zero Fabricated Metrics or Unknown Tools:** Never invent numbers or add tools the candidate cannot defend in a 5-minute live technical screen.
4. **Zero Leftover Placeholders:** Every `[X]`, `TODO`, or `TBD` must be resolved before PDF rendering.
