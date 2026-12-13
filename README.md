![SEO Intelligence Engine](docs/banner.svg)

# AI-Powered SEO Intelligence and Content Optimization Engine

[![CI](https://github.com/abithakrishanamoorthy/ai-seo-intelligence-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/abithakrishanamoorthy/ai-seo-intelligence-engine/actions/workflows/ci.yml)
![Java](https://img.shields.io/badge/Java-21-007396?logo=openjdk&logoColor=white)
![Spring Boot](https://img.shields.io/badge/Spring_Boot-4.2-6DB33F?logo=springboot&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue)

A full-stack application that crawls a website, audits its technical SEO, compares its content with a competitor
using semantic embeddings, and returns a **ranked action list** instead of a keyword dump.

**[Open the live demo](https://abithakrishanamoorthy.github.io/ai-seo-intelligence-engine/)** (read-only, recorded from a real run)

![Demo of the dashboard](demo/demo.gif)

## At a glance

| Question | Answer |
|---|---|
| Problem | SEO tools list hundreds of findings without saying which ones matter to the business |
| Solution | Every issue and page idea scored by `impact x confidence / effort`, with the reason shown |
| Technically interesting | Semantic gap analysis, AI output checked by guardrails and regenerated on failure, SSRF-aware crawler |
| Built | Java crawler, audit and scoring API; Python AI service; React dashboard; MongoDB; Docker and CI |
| Try it | [Run the demo](#installation) on two bundled fictional tea shops in one command |

## Demo and cost

> **The online demo is for demonstration only.** It is read-only and replays results recorded from a real run on
> two fictional shops. It cannot analyse new websites.

| Item | Cost |
|---|---|
| This online demo (GitHub Pages) | Free |
| Running locally (Java, Python, React, MongoDB Community, embedding model) | Free software on your own computer |
| AI briefs (Google Gemini API) | Free tier with rate limits; heavier use is billed by Google per usage |
| Hosting the full application publicly | Needs a server with at least 4 GB RAM and a domain name, usually paid |

Provider plans change, so check their current pricing before deploying.

## Problem statement
A small business rarely knows whether to fix a broken link, rewrite a title or publish a new page first. Keyword
tools add volume without direction, and unchecked AI writing produces repetitive, stuffed pages.

## Objectives
- Find technical and content problems automatically.
- Show which topics a competitor covers better, grouped by search intent.
- Rank all work by likely business impact and explain every score.
- Generate content briefs that are checked before they are shown as usable.

## Features

| Area | What is implemented |
|---|---|
| Crawler | Titles, meta descriptions, headings, images, links, status, depth; robots.txt, sitemap, JavaScript rendering |
| Technical audit | Broken and redirected links, metadata, duplicates, H1 and heading order, alt text, noindex, orphans, thin content |
| Keywords | Phrase extraction, sentence-embedding ranking, K-Means clusters, optional search-volume CSV |
| Search intent | Informational, navigational, commercial, transactional |
| Competitor gap | Missing and weak topics, with new-page or expand-page recommendations and evidence |
| AI briefs | Title, meta description, outline, questions and internal links from Gemini |
| Guardrails | Repetition, off-topic sections, keyword stuffing, copied wording |
| Content quality | Relevance, intent match, readability, topic coverage |
| Tracking | Issue status, health score, run history, Markdown report export |

## Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 18, Vite, Tailwind CSS, Recharts | Dashboard and charts |
| API | Java 21, Spring Boot, Spring Data MongoDB | Jobs, audit, scoring, persistence |
| Crawling | Java HTTP Client, Jsoup, Playwright | Fetching, parsing, rendering |
| AI service | Python, FastAPI, Sentence Transformers, scikit-learn, textstat | Embeddings, clustering, gap, quality |
| Generative AI | Google Gemini | Structured content briefs |
| Database | MongoDB | Analyses and issue status |
| Delivery | Docker Compose, Nginx, Caddy, GitHub Actions | Password, rate limits, HTTPS, CI |

## Architecture

```mermaid
flowchart LR
    U[Browser] --> R[React dashboard]
    R -->|REST| S[Spring Boot API]
    S --> C[Crawler: Jsoup and Playwright]
    C --> W[(Target and competitor sites)]
    S -->|JSON| F[FastAPI AI engine]
    F --> E[all-MiniLM-L6-v2]
    F --> G[Gemini API]
    S --> M[(MongoDB)]
```

## Workflow

```mermaid
flowchart TD
    A[Enter site and competitor] --> B[Crawl both]
    B --> C[Technical audit]
    B --> D[Extract keywords and classify intent]
    D --> E[Measure coverage on both sites]
    E --> F[Recommend new or expanded pages]
    C --> P[Score by business impact]
    F --> P
    P --> Q[Dashboard and report]
    Q --> H[Generate brief]
    H --> I{Guardrails pass?}
    I -->|no, up to 3 attempts| H
    I -->|yes| J[Usable brief]
    I -->|still failing| K[Marked needs review]
```

## AI and scoring details
- **Coverage:** best cosine similarity between a keyword and any passage of a site. Below 0.45 is *missing*;
  0.12 or more behind the competitor is *weak*.
- **Intent:** modifier rules, then similarity to example phrases; Gemini re-checks uncertain ones.
- **Priority:** issues use severity, page importance and intent value; page ideas use intent value, demand and
  coverage gap. Weights are editable.
- **Guardrails:** failures are returned to the model with the exact problem.

Full method and thresholds: [docs/architecture.md](docs/architecture.md).

## Database

```mermaid
erDiagram
    analyses ||--o{ issueStatus : "status carries across runs"
    analyses { string _id  string targetUrl  int health  array pages  array issues  array keywords  array recommendations }
    issueStatus { string _id  string target  string key  string status }
```

Collection structure and real documents: [database/](database/README.md).

## Datasets
| File | Contents |
|---|---|
| [demo/sites](demo/sites) | Two fictional shops; the target has deliberately seeded SEO faults |
| [intent_labels.csv](datasets/intent_labels.csv) | 20 hand-labelled phrases used by the intent test |
| [sample_keyword_volumes.csv](datasets/sample_keyword_volumes.csv) | **Made-up** volumes to demonstrate the import |

## API

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/analyses` | Start an analysis |
| GET | `/api/analyses` | Run history |
| GET | `/api/analyses/{id}` | Full result |
| PUT | `/api/analyses/{id}/issues` | Mark an issue open, fixed or ignored |
| PUT | `/api/analyses/{id}/weights` | Change business-value weights |
| POST | `/api/analyses/{id}/recommendations/{n}/brief` | Generate a brief |
| POST | `/api/evaluate` | Check a draft |
| GET | `/api/analyses/{id}/report` | Markdown report |

```json
POST /api/analyses
{ "targetUrl": "http://localhost:8001", "competitorUrl": "http://localhost:8002" }
```

Real captured examples: [start analysis](docs/examples/api_start_analysis.json),
[draft check](docs/examples/api_check_draft.json), [crawler output](docs/examples/crawler_output.json),
[audit issues](docs/examples/audit_issues.json), [keyword clusters](docs/examples/keyword_clusters.json),
[competitor gap](docs/examples/competitor_gap.json), [AI brief](docs/examples/content_brief.json).
[Postman collection](docs/postman).

## Competitor analysis demonstration
From the captured demo run (volumes are the sample CSV):

| Priority | Action | Keywords |
|---|---|---|
| 20.43 | New page `/matcha-powder` | matcha powder |
| 17.33 | New page `/best-teapots-compared` | best teapots compared, cast iron teapot review |
| 17.00 | Expand `/green-tea.html` | buy green tea online, buy loose leaf green |

The full result is in the [sample SEO audit report](reports/sample_audit_report.md).

## Screenshots

| Overview | Issues |
|---|---|
| ![Overview](screenshots/01-overview.png) | ![Issues](screenshots/02-issues.png) |
| **Keyword clusters** | **Competitor gap** |
| ![Keywords](screenshots/03-keywords.png) | ![Gap](screenshots/04-competitor-gap.png) |
| **AI content brief** | **Guardrails on a stuffed draft** |
| ![Brief](screenshots/07-content-brief.png) | ![Guardrails](screenshots/08-guardrails.png) |

More: [internal links](screenshots/05-links.png), [history](screenshots/06-history.png).

## Installation
Needs Java 21, Node 18+, Python 3.11+ and MongoDB. A Gemini API key is needed only for AI briefs.
Commands are for Windows PowerShell.

```powershell
git clone https://github.com/abithakrishanamoorthy/ai-seo-intelligence-engine.git
cd ai-seo-intelligence-engine
cd ai-engine; python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt; cd ..
cd frontend; npm install; cd ..
```

## Run

```powershell
$env:GEMINI_API_KEY = "your key"   # optional
.\start.ps1 -Demo                  # add -Memory to run without MongoDB
```
Open http://localhost:5173 and enter `http://localhost:8001` with competitor `http://localhost:8002`.
`-Demo` allows crawling local addresses; leave it off for real sites, and crawl only sites you may crawl.

For a password-protected public deployment with Docker and HTTPS see [docs/deployment.md](docs/deployment.md).

## Testing

| Suite | Result |
|---|---|
| JUnit (crawler, rendering, audit, scoring, address blocking) | 7 passed |
| pytest (intent, gap, guardrails, regeneration, endpoints) | 13 passed |

Details and what has **not** been tested: [docs/test_results.md](docs/test_results.md).

## Limitations
- No live search-volume or ranking data; without a CSV, demand is an estimate.
- Phrase extraction can yield fragments and overlapping recommendations.
- **Guardrails do not check facts.** AI briefs can state things about a business that are not true, so a person
  must review them before publishing.
- Tested on the bundled demo sites; thresholds need checking on large real sites. English only.
- One shared password; no individual accounts.

## Future enhancements
- Search Console integration for real queries and positions.
- A fact-grounding check for AI briefs.
- User accounts with separate histories.
- Scheduled re-crawls and change alerts.

## Developer and contributing
Developed by [abithakrishanamoorthy](https://github.com/abithakrishanamoorthy).
See [CONTRIBUTING.md](CONTRIBUTING.md). Released under the [MIT License](LICENSE).
