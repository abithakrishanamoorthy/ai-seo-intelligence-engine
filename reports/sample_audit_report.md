# SEO audit report

- Site: http://localhost:8001/
- Competitor: http://localhost:8002/
- Date: 2026-12-13T06:22:18.248Z
- Health score: 47/100
- Pages crawled: 7, issues: 18

Priority = impact x confidence / effort. Demand is estimated unless search volume was imported.

## Technical issues

| Priority | Issue | Page | Detail | Why it matters | Status |
|---|---|---|---|---|---|
| 90.0 | broken_link | http://localhost:8001/ | Links to http://localhost:8001/old-catalogue.html (status 404) | Visitors and crawlers hit a dead end, losing the visit and link value. | open |
| 55.04 | noindex | http://localhost:8001/offers.html | Meta robots tells search engines not to index this page | This page cannot appear in search results at all. | open |
| 54.0 | blocked_by_robots | http://localhost:8001/ | Links to http://localhost:8001/private/stock.html which robots.txt blocks | Search engines cannot read a page your own site links to. | open |
| 47.52 | missing_description | http://localhost:8001/green-tea.html | No meta description | Search engines pick their own snippet, which usually earns fewer clicks. | open |
| 45.76 | missing_h1 | http://localhost:8001/about.html | No H1 heading | The page does not state its topic to readers or crawlers. | open |
| 36.0 | missing_alt | http://localhost:8001/ | 1 image(s) without alt text | Images cannot rank in image search and are invisible to screen readers. | open |
| 31.68 | duplicate_title | http://localhost:8001/green-tea.html | Title "BrewLeaf Tea" is used on 2 pages | Pages with the same title compete with each other. | open |
| 26.4 | duplicate_title | http://localhost:8001/black-tea.html | Title "BrewLeaf Tea" is used on 2 pages | Pages with the same title compete with each other. | open |
| 25.34 | title_length | http://localhost:8001/green-tea.html | Title is 12 characters (aim for 30-60) | Short titles waste the space; long ones are cut off in results. | open |
| 21.12 | title_length | http://localhost:8001/black-tea.html | Title is 12 characters (aim for 30-60) | Short titles waste the space; long ones are cut off in results. | open |
| 15.6 | orphan_page | http://localhost:8001/gift-boxes.html | In the sitemap but no internal link reaches it | A page with no internal links is rarely found or ranked. | open |
| 14.4 | thin_content | http://localhost:8001/ | Only 91 words of content | Too little content to satisfy a searcher or rank for the topic. | open |
| 13.2 | description_length | http://localhost:8001/black-tea.html | Meta description is 10 characters (aim for 70-160) | A well-sized description shows in full and earns more clicks. | open |
| 11.44 | heading_skip | http://localhost:8001/about.html | Heading level jumps from H2 to H4 | A broken outline makes the page harder to scan and parse. | open |
| 11.01 | thin_content | http://localhost:8001/offers.html | Only 7 words of content | Too little content to satisfy a searcher or rank for the topic. | open |
| 10.56 | thin_content | http://localhost:8001/black-tea.html | Only 90 words of content | Too little content to satisfy a searcher or rank for the topic. | open |
| 9.15 | thin_content | http://localhost:8001/about.html | Only 23 words of content | Too little content to satisfy a searcher or rank for the topic. | open |
| 8.32 | thin_content | http://localhost:8001/gift-boxes.html | Only 33 words of content | Too little content to satisfy a searcher or rank for the topic. | open |

## Recommended pages

### 20.43 - Create /matcha-powder

- Topic: Matcha Powder (commercial)
- Keywords: matcha powder
- Why: The competitor covers 'matcha powder' at 100% similarity against your 38% across 1 related commercial keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.8, demand 0.9 (imported volume), coverage gap 0.62

### 17.33 - Create /best-teapots-compared

- Topic: Best Teapots Compared (commercial)
- Keywords: best teapots compared, cast iron teapot review
- Why: The competitor covers 'best teapots compared' at 100% similarity against your 45% across 2 related commercial keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.8, demand 0.76 (imported volume), coverage gap 0.55

### 17.0 - Expand http://localhost:8001/green-tea.html

- Topic: Buy Green Tea Online (transactional)
- Keywords: buy green tea online, buy loose leaf green
- Why: The competitor covers 'buy green tea online' at 93% similarity against your 76% across 2 related transactional keyword(s). Your page http://localhost:8001/green-tea.html already touches the topic, so expanding it avoids two pages competing for the same query.
- Score basis: intent value 1.0, demand 1.0 (imported volume), coverage gap 0.2

### 14.28 - Create /monthly-tea-subscription-box

- Topic: Monthly Tea Subscription Box (transactional)
- Keywords: monthly tea subscription box, subscribe to a tea, tea box
- Why: The competitor covers 'monthly tea subscription box' at 98% similarity against your 67% across 3 related transactional keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 1.0, demand 0.82 (imported volume), coverage gap 0.31

### 12.0 - Create /matcha-whisk-and-bowl

- Topic: Matcha Whisk And Bowl (transactional)
- Keywords: matcha whisk and bowl, whisk and bowl set
- Why: The competitor covers 'matcha whisk and bowl' at 100% similarity against your 35% across 2 related transactional keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 1.0, demand 0.6 (estimate from keyword count), coverage gap 0.65

### 9.0 - Create /ceremonial-matcha-powder

- Topic: Ceremonial Matcha Powder (transactional)
- Keywords: ceremonial matcha powder
- Why: The competitor covers 'ceremonial matcha powder' at 100% similarity against your 27% across 1 related transactional keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 1.0, demand 0.45 (estimate from keyword count), coverage gap 0.73

### 9.0 - Create /glass-teapot-with-infuser

- Topic: Glass Teapot With Infuser (transactional)
- Keywords: glass teapot with infuser
- Why: The competitor covers 'glass teapot with infuser' at 100% similarity against your 47% across 1 related transactional keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 1.0, demand 0.45 (estimate from keyword count), coverage gap 0.53

### 8.35 - Create /oolong-and-teaware

- Topic: Oolong And Teaware (commercial)
- Keywords: oolong and teaware, tea and teaware
- Why: The competitor covers 'oolong and teaware' at 100% similarity against your 56% across 2 related commercial keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.8, demand 0.6 (estimate from keyword count), coverage gap 0.43

### 7.2 - Create /cast-iron

- Topic: Cast Iron (commercial)
- Keywords: cast iron
- Why: The competitor covers 'cast iron' at 82% similarity against your 20% across 1 related commercial keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.8, demand 0.45 (estimate from keyword count), coverage gap 0.62

### 5.28 - Create /brew-oolong-tea

- Topic: Brew Oolong Tea (informational)
- Keywords: brew oolong tea, taste and brewing
- Why: The competitor covers 'brew oolong tea' at 88% similarity against your 63% across 2 related informational keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.5, demand 0.74 (imported volume), coverage gap 0.25

### 4.5 - Create /matcha-whisk

- Topic: Matcha Whisk (informational)
- Keywords: matcha whisk
- Why: The competitor covers 'matcha whisk' at 87% similarity against your 24% across 1 related informational keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.5, demand 0.45 (estimate from keyword count), coverage gap 0.63

### 4.5 - Create /make-a-matcha-latte

- Topic: Make A Matcha Latte (informational)
- Keywords: make a matcha latte
- Why: The competitor covers 'make a matcha latte' at 100% similarity against your 31% across 1 related informational keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.5, demand 0.45 (estimate from keyword count), coverage gap 0.69

### 3.68 - Create /glass-and-clay

- Topic: Glass And Clay (informational)
- Keywords: glass and clay
- Why: The competitor covers 'glass and clay' at 72% similarity against your 31% across 1 related informational keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.5, demand 0.45 (estimate from keyword count), coverage gap 0.41

### 1.98 - Create /green-tea-health-benefits

- Topic: Green Tea Health Benefits (informational)
- Keywords: green tea health benefits
- Why: The competitor covers 'green tea health benefits' at 100% similarity against your 78% across 1 related informational keyword(s). No existing page is close enough, so this needs its own page.
- Score basis: intent value 0.5, demand 0.45 (estimate from keyword count), coverage gap 0.22

## Internal links

| Priority | From | To | Anchor |
|---|---|---|---|
| 20.38 | http://localhost:8001/ | http://localhost:8001/gift-boxes.html | tea gift boxes |
| 17.8 | http://localhost:8001/about.html | http://localhost:8001/gift-boxes.html | tea gift boxes |

## Content quality

| Page | Overall | Relevance | Intent | Readability | Coverage |
|---|---|---|---|---|---|
| http://localhost:8001/ | 82 | 100 | 30 | 100 | 100 |
| http://localhost:8001/green-tea.html | 100 | 100 | 100 | 100 | 100 |
| http://localhost:8001/black-tea.html | 89 | 100 | 56 | 100 | 100 |
| http://localhost:8001/about.html | 99 | 96 | 100 | 100 | 100 |
| http://localhost:8001/offers.html | 100 | 100 | 100 | 100 | 100 |
| http://localhost:8001/gift-boxes.html | 100 | 100 | 100 | 100 | 100 |
