# Database

MongoDB, database `seo`. Two collections.

```mermaid
erDiagram
    analyses ||--o{ issueStatus : "statuses carry over by targetUrl"
    analyses {
        string _id PK
        date createdAt
        string status "running, done, failed"
        string targetUrl
        string competitorUrl
        int health "0-100"
        array pages "crawled data"
        array competitorPages
        array issues "with priority and factors"
        array keywords "intent, cluster, coverage"
        array clusters
        array recommendations "may hold an AI brief"
        array links
        array quality
    }
    issueStatus {
        string _id PK "target and issue key"
        string target
        string key
        string status "open, fixed, ignored"
    }
```

One analysis is one document, which keeps reads simple. Crawls are capped at 60 pages and 8,000 characters of text
per page to stay well below MongoDB's 16 MB document limit.

Real documents from a demo run (long arrays shortened):
[analysis](../docs/examples/mongodb_analysis.json), [issue status](../docs/examples/mongodb_issue_status.json).
