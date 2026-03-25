# Product Requirements Document
# University AI Enrollment Assistant

**Version:** 1.0
**Date:** 2026-03-25
**Status:** Implemented

---

## 1. Overview

### 1.1 Product Summary

The University AI Enrollment Assistant is a multi-agent conversational system that runs entirely inside the Claude Code terminal. Students type natural-language queries directly into the terminal and receive structured, data-backed responses from specialized AI agents — without needing to navigate a web portal, call the registrar, or wait in line.

### 1.2 Problem Statement

University enrollment involves four separate concerns — document submission, deadline tracking, financial planning, and general inquiry — each handled by a different office. Students must visit or contact multiple departments to get a complete picture of their enrollment status. This creates friction, missed deadlines, and drop-off.

### 1.3 Solution

A single conversational interface backed by four specialist agents. The student asks one question in plain language; the system routes it to the right agent, queries the database, and returns a structured answer — all within the same terminal session.

---

## 2. Goals and Non-Goals

### Goals
- Answer general enrollment questions without requiring a student ID
- Audit a student's submitted documents against official requirements
- Track enrollment deadlines and cross-reference them against the student's milestone progress
- Calculate net enrollment cost after scholarships and financial aid
- Run all four agents in sequence for a full enrollment status check
- Simulate email alerts for urgent deadlines (with student confirmation)

### Non-Goals
- This is not a web application or REST API
- It does not send real emails
- It does not integrate with external systems (Google Drive, LMS, payment gateways)
- It does not allow students to submit or upload documents
- It does not replace the Registrar, Cashier's Office, or Admissions Office

---

## 3. Users

**Primary user:** Prospective and currently enrolled university students who interact via the Claude Code terminal.

**Secondary user:** OJT developers building and extending the system.

---

## 4. System Architecture

### 4.1 Runtime

The system runs inside **Claude Code** — Anthropic's CLI tool. There is no standalone Python server, no API key management, and no HTTP layer. Claude Code itself is the AI runtime; CLAUDE.md files are the instruction layer.

### 4.2 Orchestration Model

```
Student message
      │
      ▼
CLAUDE.md (root) — Master Orchestrator
      │
      ├── intent: faq        →  .claude/agents/faq.md
      ├── intent: audit      →  .claude/agents/auditor.md
      ├── intent: deadline   →  .claude/agents/deadline.md
      ├── intent: financial  →  .claude/agents/financial.md
      └── intent: full_pipeline → auditor + deadline + financial (in sequence)
```

- The root `CLAUDE.md` is always loaded into context.
- Agent files under `.claude/agents/` are loaded **on-demand only** — reducing baseline token consumption.
- Each agent runs Python CLI tool scripts via the Bash tool. Tools print JSON to stdout.

### 4.3 Data Layer

All data is stored in a single SQLite database: `data/enrollment.db`.

| Table | Contents |
|---|---|
| `students` | Student ID, name, email, program, student type |
| `milestones` | Per-student milestone progress (completed / pending) |
| `documents` | Student uploaded documents with mock text content |
| `brochures` | University brochures and program guides |
| `tuition` | Tuition and miscellaneous fees per program |
| `scholarships` | Scholarship amounts and GPA requirements |
| `deadlines` | Enrollment deadlines with dates |
| `email_log` | Simulated outgoing email log |

The database is initialized by running `python seed_db.py` once. The `--reset` flag drops and recreates all tables.

---

## 5. Agents

### 5.1 Orchestrator (`CLAUDE.md`)

**Role:** Intent classification and agent routing.

**Intent classification:**

| Intent | Trigger |
|---|---|
| `faq` | Questions about programs, tuition, admission requirements, scholarships, application process |
| `audit` | Documents, transcripts, missing files, verification |
| `deadline` | Dates, deadlines, reminders, days remaining, milestones |
| `financial` | Fees, cost, payment, scholarship eligibility, net cost |
| `full_pipeline` | "What do I need to do", general status check, everything at once |

**Student ID rule:** Only required for `audit`, `deadline`, `financial`, `full_pipeline`. Never required for `faq`.

---

### 5.2 FAQ Agent (`.claude/agents/faq.md`)

**Role:** Answer general questions using university brochure data only.

**Tools:**

| Script | Purpose |
|---|---|
| `faq/tools/search_brochures.py --query "<keywords>"` | Find relevant brochures by keyword |
| `faq/tools/read_document.py --brochure-id "<id>"` | Read full brochure content |

**Behavior:**
1. Search brochures matching the student's keywords
2. Read full content of each matching brochure
3. Answer using only what the documents say
4. If nothing is found, direct the student to the admissions office

**Hard rules:**
- Never answer from general knowledge
- Never invent tuition figures, program details, or policies
- Never cite a document that was not actually retrieved
- If two documents conflict, cite both and note the discrepancy

---

### 5.3 Auditor Agent (`.claude/agents/auditor.md`)

**Role:** Pre-screen a student's uploaded documents against official requirements.

**Tools:**

| Script | Purpose |
|---|---|
| `auditor/tools/list_student_docs.py --student-id "<id>"` | List submitted documents |
| `auditor/tools/fetch_document.py --doc-id "<id>"` | Read a document's content |
| `auditor/tools/check_requirements.py --student-id "<id>"` | Gap analysis vs requirements |

**Behavior:**
1. List all documents the student has submitted
2. Read each document and extract key details (GPA, ID expiry, PSA paper, medical date, etc.)
3. Run gap analysis against `data/requirements.json`
4. Produce an audit report: Verified ✓, Missing ✗, Flagged ⚠

**Document requirement rules:**
- Freshman: transcript, birth certificate, government ID, good moral, medical certificate, photos
- Transferee: adds honorable dismissal
- All: documents verified against `data/requirements.json`

**Hard rules:**
- Never mark a document verified without reading its content
- Never guess at GPA — use the exact figure from the transcript
- Never send emails — that is the deadline agent's responsibility

---

### 5.4 Deadline Agent (`.claude/agents/deadline.md`)

**Role:** Show upcoming deadlines cross-referenced against the student's milestone progress.

**Tools:**

| Script | Purpose |
|---|---|
| `deadline/tools/get_deadlines.py [--days 60]` | Fetch upcoming deadlines |
| `deadline/tools/get_student_progress.py --student-id "<id>"` | Get milestone status |
| `deadline/tools/send_alert_email.py --to --student-name --deadline-name --days-remaining` | Log simulated email alert |

**Behavior:**
1. Fetch all upcoming deadlines within the look-ahead window (default 60 days)
2. Fetch the student's completed and pending milestones
3. Cross-reference: match deadlines to pending milestones
4. If any deadline is ≤ 48 hours away and the related milestone is pending, offer to send a reminder email
5. Only run `send_alert_email.py` after explicit student confirmation

**Milestones tracked per student:**
- documents_submitted
- documents_verified
- entrance_exam_scheduled
- entrance_exam_passed
- enrollment_form_submitted
- payment_confirmed
- id_released
- enrolled

**Hard rules:**
- Never send an email without explicit student confirmation in the same conversation
- Days remaining must be computed from today's actual date
- Never invent deadlines

---

### 5.5 Financial Agent (`.claude/agents/financial.md`)

**Role:** Calculate net enrollment cost after scholarships and financial aid.

**Tools:**

| Script | Purpose |
|---|---|
| `financial/tools/get_tuition.py --program "<program>"` | Tuition and fees per semester |
| `financial/tools/get_scholarships.py [--gpa <value>]` | Scholarships with eligibility |
| `financial/tools/calculate_costs.py --tuition-per-semester --aid-per-semester --semesters` | Net cost calculation |

**Behavior:**
1. Fetch tuition for the student's program
2. Fetch scholarships — pass `--gpa` only if GPA is already known from the session
3. Sum all eligible scholarship amounts for `--aid-per-semester`
4. Calculate net cost using the correct semester count
5. Present gross and net figures side by side

**Semester count rules:**
- 4-year programs: 8 semesters
- 5-year programs (Civil Eng, Mech Eng, ECE, CpE, BSA, Nursing): 10 semesters

**Scholarships available:**

| Scholarship | Amount/Sem | GPA Requirement |
|---|---|---|
| Academic Excellence Award | ₱15,000 | 1.25 or better |
| Honor Student Grant | ₱8,000 | 1.50 or better |
| Financial Assistance Program (FAP) | ₱5,000 | None |
| Athlete Scholarship | ₱6,000 | None |
| Student Assistant Program (Work Study) | ₱4,000 | None |

**Hard rules:**
- Never invent tuition figures
- If GPA is unknown, show scholarships with eligibility as "Unknown — GPA required"
- Always show both gross and net figures
- For installment/payment mode questions, direct the student to the Cashier's Office

---

## 6. Data

### 6.1 Seed Data Summary

| Entity | Count |
|---|---|
| Students | 12 |
| Documents | 60 |
| Brochures | 8 |
| Tuition records | 12 programs |
| Scholarships | 5 |
| Deadlines | 8 |

### 6.2 Programs Covered

**College of Computing:** BS Computer Science, BS Information Technology, BS Information Systems
**College of Engineering:** BS Civil Engineering, BS Mechanical Engineering, BS Electronics Engineering, BS Computer Engineering
**College of Business:** BS Accountancy, BS Business Administration
**College of Education:** BS Elementary Education, BS Secondary Education
**College of Health Sciences:** BS Nursing

### 6.3 Student Test IDs

| ID | Name | Program | Type |
|---|---|---|---|
| STU-2026-001 | Juan dela Cruz | BS Computer Science | freshman |
| STU-2026-002 | Maria Santos | BS Nursing | freshman |
| STU-2026-003 | Carlos Reyes | BS Civil Engineering | transferee |
| STU-2026-004 | Ana Mendoza | BS Accountancy | freshman |
| STU-2026-005 | Miguel Torres | BS Information Technology | freshman |
| STU-2026-006 | Sofia Garcia | BS Business Administration | freshman |
| STU-2026-007 | Jose Fernandez | BS Electronics Engineering | transferee |
| STU-2026-008 | Isabella Ramos | BS Elementary Education | freshman |
| STU-2026-009 | Luis Villanueva | BS Secondary Education | freshman |
| STU-2026-010 | Carmen Bautista | BS Information Systems | freshman |
| STU-2026-011 | Ricardo Castillo | BS Mechanical Engineering | transferee |
| STU-2026-012 | Elena Morales | BS Computer Engineering | freshman |

---

## 7. Tool Scripts Reference

```
faq/tools/
├── search_brochures.py     --query "<keywords>"
└── read_document.py        --brochure-id "<id>"

auditor/tools/
├── list_student_docs.py    --student-id "<id>"
├── fetch_document.py       --doc-id "<id>"
└── check_requirements.py   --student-id "<id>"

deadline/tools/
├── get_deadlines.py        [--days 60]
├── get_student_progress.py --student-id "<id>"
└── send_alert_email.py     --to --student-name --deadline-name --days-remaining

financial/tools/
├── get_tuition.py          --program "<program>"
├── get_scholarships.py     [--gpa <value>]
└── calculate_costs.py      --tuition-per-semester --aid-per-semester --semesters
```

All scripts:
- Print JSON to stdout
- Exit 0 on success, 1 on error
- Return `{"error": "..."}` on failure

---

## 8. Setup

```bash
# 1. Clone / open the project in Claude Code
cd enrollment-system

# 2. Initialize the database (run once)
python seed_db.py

# 3. To reset and reseed
python seed_db.py --reset

# 4. Start Claude Code in the project directory
claude
```

No pip installs required. Uses Python's built-in `sqlite3` module.

---

## 9. Configuration

### `.claude/settings.json`

```json
{
  "permissions": {
    "allow": [
      "Bash(python *)",
      "Bash(python3 *)"
    ]
  }
}
```

This allows all Python tool scripts to run without per-command confirmation prompts.

---

## 10. Constraints and Design Decisions

| Decision | Rationale |
|---|---|
| Claude Code as runtime (not standalone app) | No API key management; Claude handles LLM calls natively |
| `.claude/agents/` over per-folder CLAUDE.md | Agent files only loaded on invocation — reduces baseline token usage |
| SQLite over JSON file | Targeted queries instead of loading entire dataset into context |
| No external dependencies | `sqlite3` is built into Python; zero install friction |
| Mock text content in documents | Simulates document parsing without needing actual file upload/OCR |
| Simulated email log | Demonstrates email workflow without real SMTP integration |
| No real-time data | All data is seeded and static; no live registrar system integration |
