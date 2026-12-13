package com.seo.audit;

import com.seo.crawler.CrawlResult;
import com.seo.model.Issue;
import com.seo.model.Page;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;
import org.springframework.stereotype.Service;

/** Deterministic technical checks. Severity and effort are 1..5. */
@Service
public class Auditor {

    public List<Issue> audit(CrawlResult crawl) {
        List<Issue> issues = new ArrayList<>();
        Map<String, Page> byUrl = crawl.pages().stream()
                .collect(Collectors.toMap(Page::url, Function.identity(), (a, b) -> a, LinkedHashMap::new));
        List<Page> ok = crawl.pages().stream().filter(p -> p.status() == 200 && p.redirectedTo() == null).toList();

        for (Page p : ok) {
            for (String link : p.links()) {
                Page target = byUrl.get(link);
                if (target != null && target.status() != 200)
                    issues.add(new Issue("broken_link", p.url(), "Links to " + link + " (status " + target.status() + ")", 5, 1));
                else if (target != null && target.redirectedTo() != null)
                    issues.add(new Issue("redirected_link", p.url(), "Links to " + link + " which redirects", 2, 1));
                if (crawl.blocked().contains(link))
                    issues.add(new Issue("blocked_by_robots", p.url(), "Links to " + link + " which robots.txt blocks", 3, 1));
            }
            checkPage(p, issues);
            if (p.depth() < 0) issues.add(new Issue("orphan_page", p.url(), "In the sitemap but no internal link reaches it", 3, 2));
            if (p.depth() > 3) issues.add(new Issue("deep_page", p.url(), p.depth() + " clicks from the start page", 2, 2));
            if (!crawl.sitemapUrls().isEmpty() && !crawl.sitemapUrls().contains(p.url()) && !noindex(p))
                issues.add(new Issue("not_in_sitemap", p.url(), "Missing from the XML sitemap", 1, 1));
        }
        duplicates(ok, Page::title, "duplicate_title", "Title", 4, issues);
        duplicates(ok, Page::metaDescription, "duplicate_description", "Meta description", 3, issues);
        return new ArrayList<>(issues.stream()
                .collect(Collectors.toMap(i -> i.key, Function.identity(), (a, b) -> a, LinkedHashMap::new)).values());
    }

    private void checkPage(Page p, List<Issue> issues) {
        if (p.title().isBlank()) issues.add(new Issue("missing_title", p.url(), "No <title>", 5, 1));
        else if (p.title().length() < 30 || p.title().length() > 60)
            issues.add(new Issue("title_length", p.url(), "Title is " + p.title().length() + " characters (aim for 30-60)", 2, 1));
        int description = p.metaDescription().length();
        if (description == 0) issues.add(new Issue("missing_description", p.url(), "No meta description", 3, 1));
        else if (description < 70 || description > 160)
            issues.add(new Issue("description_length", p.url(), "Meta description is " + description + " characters (aim for 70-160)", 1, 1));
        long h1 = p.headings().stream().filter(h -> h.level() == 1).count();
        if (h1 == 0) issues.add(new Issue("missing_h1", p.url(), "No H1 heading", 4, 1));
        if (h1 > 1) issues.add(new Issue("multiple_h1", p.url(), h1 + " H1 headings", 2, 1));
        int previous = 0;
        for (Page.Heading h : p.headings()) {
            if (previous > 0 && h.level() > previous + 1) {
                issues.add(new Issue("heading_skip", p.url(), "Heading level jumps from H" + previous + " to H" + h.level(), 1, 1));
                break;
            }
            previous = h.level();
        }
        long noAlt = p.images().stream().filter(i -> i.alt() == null).count();
        if (noAlt > 0) issues.add(new Issue("missing_alt", p.url(), noAlt + " image(s) without alt text", 2, 1));
        if (noindex(p)) issues.add(new Issue("noindex", p.url(), "Meta robots tells search engines not to index this page", 4, 1));
        int words = p.text().isBlank() ? 0 : p.text().split("\\s+").length;
        if (words < 100) issues.add(new Issue("thin_content", p.url(), "Only " + words + " words of content", 3, 3));
    }

    private static boolean noindex(Page p) {
        return p.robots().contains("noindex");
    }

    private void duplicates(List<Page> pages, Function<Page, String> field, String type, String label, int severity,
                            List<Issue> issues) {
        pages.stream().filter(p -> !field.apply(p).isBlank()).collect(Collectors.groupingBy(field))
                .forEach((value, group) -> {
                    if (group.size() > 1) group.forEach(p -> issues.add(new Issue(type, p.url(),
                            label + " \"" + value + "\" is used on " + group.size() + " pages", severity, 2)));
                });
    }
}
