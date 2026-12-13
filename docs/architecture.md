# Architecture and method

```
React (5173) --REST--> Spring Boot (8080) --JSON--> FastAPI (8000) --> Gemini API
                            |
                         MongoDB
```
Java crawls, audits, scores and stores. Python is stateless and does the language work.

## Crawling
Breadth-first from the start URL (60 pages by default), honouring robots.txt, then sitemap URLs no link reached
(orphans). Jsoup parses; Playwright renders pages with almost no text before JavaScript runs. Every redirect hop
is checked so the crawler cannot be steered to private addresses (unless explicitly allowed).

## Keywords, intent and gap
- Candidates are 2-4 word phrases from titles, headings and repeated body text, ranked with all-MiniLM-L6-v2.
- Clusters: K-Means, k chosen by silhouette score.
- Intent: modifier rules, then similarity to example phrases; Gemini re-checks low-confidence ones if a key is set.
- Coverage: best similarity between a keyword and any passage of a site (+0.2 for an exact phrase).
  Below 0.45 is **missing**; 0.12 or more behind the competitor is **weak**.
- Weak and missing keywords are grouped by intent, then topic. An existing page is expanded only if it already
  uses at least 60% of the topic's distinctive words; otherwise a new page is proposed.

## Priority score
`priority = impact x confidence / effort`

| | Technical issue | Page recommendation |
|---|---|---|
| impact (0-100) | severity, page importance, intent value | intent value x demand x coverage gap |
| confidence | 1.0 (0.8 for length-based checks) | 0.85 with imported volume, 0.6 estimated |
| effort | 1-3 per check | new page 3, expand 2 |

Page importance comes from inlinks and click depth, or the value you set. Intent values are editable.
**Health score:** average over pages of `100 - 6 x (sum of open issue severities)`, not below 0.

## Keeping AI content honest
Every brief passes four checks. A failure is sent back to Gemini with the exact problem, up to 3 attempts,
after which the brief is labelled **needs review**.

| Check | Rule |
|---|---|
| Repetition | two headings or sentences with similarity >= 0.92, or a 4-word phrase used more than 3 times |
| Relevance | every section needs similarity >= 0.25 to some target keyword |
| Stuffing | a keyword used more than 3 times and above 3% of words |
| Copying | 8 consecutive words shared with a competitor page or another of your pages |

The prompt also forbids invented prices, statistics and claims, and suggested links are limited to real URLs.
The same checks are available for your own drafts in Content Studio.

## Limitations
- No live search volume or ranking data. Without a CSV, demand is an estimate and is labelled so.
- "Keywords" are what the two sites write about, not what people are proven to search for.
- Phrase extraction is imperfect: some fragments ("cast iron") survive, and one topic can produce separate
  recommendations for different intents. Review before writing pages.
- Thresholds were tuned on the small demo sites; re-check them on larger real sites. English only.
- The guardrails do not verify facts. A person should review every AI brief.
- No user accounts: run it locally, do not expose it to the internet.
