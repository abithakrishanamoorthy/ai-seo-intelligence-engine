package com.seo.scoring;

import com.seo.model.Analysis;
import com.seo.model.Issue;
import com.seo.model.Page;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Service;

/** priority = impact x confidence / effort, with impact on a 0..100 scale. */
@Service
public class Scorer {
    public static final Map<String, Double> DEFAULT_INTENT_VALUES = Map.of(
            "transactional", 1.0, "commercial", 0.8, "informational", 0.5, "navigational", 0.3);

    private static final Map<String, String> WHY = Map.ofEntries(
            Map.entry("broken_link", "Visitors and crawlers hit a dead end, losing the visit and link value."),
            Map.entry("redirected_link", "Each redirect slows the visitor and wastes crawl budget."),
            Map.entry("blocked_by_robots", "Search engines cannot read a page your own site links to."),
            Map.entry("orphan_page", "A page with no internal links is rarely found or ranked."),
            Map.entry("deep_page", "Pages far from the start page are crawled less and rank worse."),
            Map.entry("not_in_sitemap", "The sitemap helps search engines discover pages sooner."),
            Map.entry("missing_title", "The title is the strongest on-page signal and the headline in results."),
            Map.entry("title_length", "Short titles waste the space; long ones are cut off in results."),
            Map.entry("missing_description", "Search engines pick their own snippet, which usually earns fewer clicks."),
            Map.entry("description_length", "A well-sized description shows in full and earns more clicks."),
            Map.entry("duplicate_title", "Pages with the same title compete with each other."),
            Map.entry("duplicate_description", "Repeated snippets do not tell searchers which page to choose."),
            Map.entry("missing_h1", "The page does not state its topic to readers or crawlers."),
            Map.entry("multiple_h1", "Several H1 headings blur the main topic."),
            Map.entry("heading_skip", "A broken outline makes the page harder to scan and parse."),
            Map.entry("missing_alt", "Images cannot rank in image search and are invisible to screen readers."),
            Map.entry("noindex", "This page cannot appear in search results at all."),
            Map.entry("thin_content", "Too little content to satisfy a searcher or rank for the topic."));

    public void score(Analysis a) {
        Map<String, Double> values = new LinkedHashMap<>(DEFAULT_INTENT_VALUES);
        values.putAll(a.intentValues);
        a.intentValues = values;

        for (Issue issue : a.issues) {
            double importance = importance(a, issue.url);
            String intent = pageIntent(a, issue.url);
            double intentValue = values.getOrDefault(intent, 0.5);
            double confidence = issue.type.equals("thin_content") || issue.type.equals("title_length") ? 0.8 : 1.0;
            double impact = 100 * (issue.severity / 5.0) * (0.4 + 0.6 * importance) * (0.5 + 0.5 * intentValue);
            issue.priority = round(impact * confidence / issue.effort);
            issue.factors = factors(impact, confidence, issue.effort,
                    "severity " + issue.severity + "/5, page importance " + round(importance) + ", " + intent + " page");
            issue.why = WHY.getOrDefault(issue.type, "");
        }
        a.issues.sort(Comparator.comparingDouble((Issue i) -> i.priority).reversed());

        int maxVolume = a.keywords.stream().mapToInt(k -> number(k.get("volume")).intValue()).max().orElse(0);
        for (Map<String, Object> r : a.recommendations) {
            int volume = number(r.get("volume")).intValue();
            int size = ((List<?>) r.get("keywords")).size();
            boolean measured = volume > 0 && maxVolume > 0;
            double demand = measured ? Math.min(1, Math.log10(volume + 1) / Math.log10(maxVolume + 1))
                    : Math.min(1, 0.3 + 0.15 * size);
            double gap = Math.max(0.2, number(r.get("competitorCoverage")).doubleValue()
                    - number(r.get("targetCoverage")).doubleValue());
            double intentValue = values.getOrDefault((String) r.get("intent"), 0.5);
            double impact = 100 * intentValue * demand * Math.min(1, gap * 2);
            double confidence = measured ? 0.85 : 0.6;
            int effort = "new_page".equals(r.get("action")) ? 3 : 2;
            r.put("priority", round(impact * confidence / effort));
            r.put("factors", factors(impact, confidence, effort, "intent value " + intentValue + ", demand "
                    + round(demand) + (measured ? " (imported volume)" : " (estimate from keyword count)")
                    + ", coverage gap " + round(gap)));
        }
        a.recommendations.sort(byPriority());

        for (Map<String, Object> link : a.links) {
            double impact = 100 * number(link.get("similarity")).doubleValue()
                    * (0.4 + 0.6 * importance(a, (String) link.get("to")));
            link.put("priority", round(impact * 0.7));
        }
        a.links.sort(byPriority());
        a.health = health(a);
    }

    /** Average over pages of 100 minus 6 points per severity point of each open issue. */
    int health(Analysis a) {
        List<Page> pages = a.pages.stream().filter(p -> p.status() == 200).toList();
        if (pages.isEmpty()) return 0;
        double total = 0;
        for (Page p : pages) {
            int penalty = a.issues.stream().filter(i -> i.url.equals(p.url()) && i.status.equals("open"))
                    .mapToInt(i -> i.severity * 6).sum();
            total += Math.max(0, 100 - penalty);
        }
        return (int) Math.round(total / pages.size());
    }

    /** A value set by the user wins; otherwise inlinks and click depth. */
    double importance(Analysis a, String url) {
        for (var v : a.pageValues) if (v.url().equals(url)) return v.value();
        long inlinks = a.pages.stream().filter(p -> !p.url().equals(url) && p.links().contains(url)).count();
        int depth = a.pages.stream().filter(p -> p.url().equals(url)).mapToInt(Page::depth).findFirst().orElse(2);
        double depthBonus = depth == 0 ? 0.4 : depth == 1 ? 0.2 : 0.0;
        return Math.min(1.0, 0.2 + 0.08 * inlinks + depthBonus);
    }

    private String pageIntent(Analysis a, String url) {
        Map<String, Long> counts = new LinkedHashMap<>();
        for (var k : a.keywords)
            if (url.equals(k.get("targetUrl"))) counts.merge((String) k.get("intent"), 1L, Long::sum);
        return counts.entrySet().stream().max(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse("informational");
    }

    private static Comparator<Map<String, Object>> byPriority() {
        Comparator<Map<String, Object>> ascending = Comparator.comparingDouble(m -> number(m.get("priority")).doubleValue());
        return ascending.reversed();
    }

    private static Map<String, Object> factors(double impact, double confidence, int effort, String basis) {
        return Map.of("impact", round(impact), "confidence", confidence, "effort", effort, "basis", basis);
    }

    private static Number number(Object value) {
        return value instanceof Number n ? n : 0;
    }

    private static double round(double v) {
        return Math.round(v * 100) / 100.0;
    }
}
