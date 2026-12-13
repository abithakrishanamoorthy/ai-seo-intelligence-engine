package com.seo.api;

import com.seo.model.Analysis;
import java.util.List;
import java.util.Map;

/** Markdown export of one analysis. */
final class Report {
    private Report() {}

    @SuppressWarnings("unchecked")
    static String markdown(Analysis a) {
        StringBuilder s = new StringBuilder("# SEO audit report\n\n");
        s.append("- Site: ").append(a.targetUrl).append('\n');
        if (a.competitorUrl != null) s.append("- Competitor: ").append(a.competitorUrl).append('\n');
        s.append("- Date: ").append(a.createdAt).append('\n');
        s.append("- Health score: ").append(a.health).append("/100\n");
        s.append("- Pages crawled: ").append(a.pages.size()).append(", issues: ").append(a.issues.size()).append("\n\n");
        s.append("Priority = impact x confidence / effort. Demand is estimated unless search volume was imported.\n\n");
        s.append("## Technical issues\n\n| Priority | Issue | Page | Detail | Why it matters | Status |\n|---|---|---|---|---|---|\n");
        a.issues.forEach(i -> row(s, i.priority, i.type, i.url, i.detail, i.why, i.status));
        s.append("\n## Recommended pages\n\n");
        for (var r : a.recommendations) {
            s.append("### ").append(r.get("priority")).append(" - ")
                    .append("new_page".equals(r.get("action")) ? "Create " : "Expand ").append(r.get("url")).append("\n\n")
                    .append("- Topic: ").append(r.get("title")).append(" (").append(r.get("intent")).append(")\n")
                    .append("- Keywords: ").append(String.join(", ", (List<String>) r.get("keywords"))).append('\n')
                    .append("- Why: ").append(r.get("why")).append('\n')
                    .append("- Score basis: ").append(((Map<String, Object>) r.get("factors")).get("basis")).append("\n\n");
        }
        s.append("## Internal links\n\n| Priority | From | To | Anchor |\n|---|---|---|---|\n");
        a.links.forEach(l -> row(s, l.get("priority"), l.get("from"), l.get("to"), l.get("anchor")));
        s.append("\n## Content quality\n\n| Page | Overall | Relevance | Intent | Readability | Coverage |\n|---|---|---|---|---|---|\n");
        a.quality.forEach(q -> row(s, q.get("url"), q.get("overall"), q.get("relevance"), q.get("intent"),
                q.get("readability"), q.get("coverage")));
        return s.toString();
    }

    private static void row(StringBuilder s, Object... cells) {
        s.append('|');
        for (Object c : cells) s.append(' ').append(String.valueOf(c).replace("|", "\\|")).append(" |");
        s.append('\n');
    }
}
