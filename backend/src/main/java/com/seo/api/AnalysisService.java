package com.seo.api;

import com.seo.audit.Auditor;
import com.seo.crawler.CrawlResult;
import com.seo.crawler.Crawler;
import com.seo.model.Analysis;
import com.seo.model.Page;
import com.seo.repo.Store;
import com.seo.scoring.Scorer;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;

@Service
public class AnalysisService {
    private final Crawler crawler;
    private final Auditor auditor;
    private final Scorer scorer;
    private final AiClient ai;
    private final Store store;

    public AnalysisService(Crawler crawler, Auditor auditor, Scorer scorer, AiClient ai, Store store) {
        this.crawler = crawler;
        this.auditor = auditor;
        this.scorer = scorer;
        this.ai = ai;
        this.store = store;
    }

    @Async
    @SuppressWarnings("unchecked")
    public void run(Analysis a, Map<String, Integer> volumes) {
        try {
            stage(a, "crawling your site");
            CrawlResult target = crawler.crawl(a.targetUrl);
            a.pages = target.pages();
            if (a.competitorUrl != null) {
                stage(a, "crawling the competitor");
                a.competitorPages = crawler.crawl(a.competitorUrl).pages();
            }
            stage(a, "auditing");
            a.issues = auditor.audit(target);
            Map<String, String> statuses = store.statuses(a.targetUrl);
            a.issues.forEach(i -> i.status = statuses.getOrDefault(i.key, "open"));
            scorer.score(a);
            try {
                stage(a, "analysing keywords");
                var result = ai.post("/analyze",
                        Map.of("target", a.pages, "competitor", a.competitorPages, "volumes", volumes));
                a.keywords = (List<Map<String, Object>>) result.get("keywords");
                a.clusters = (List<Map<String, Object>>) result.get("clusters");
                a.recommendations = (List<Map<String, Object>>) result.get("recommendations");
                a.links = (List<Map<String, Object>>) result.get("links");
                a.quality = (List<Map<String, Object>>) result.get("quality");
                scorer.score(a);
            } catch (RuntimeException e) {
                // the technical audit is still worth showing
                a.error = "Keyword analysis failed, is the AI service running? " + e.getMessage();
            }
            a.status = "done";
            stage(a, "done");
        } catch (RuntimeException e) {
            a.status = "failed";
            a.error = e.getMessage();
            store.save(a);
        }
    }

    public Map<String, Object> brief(Analysis a, Map<String, Object> rec) {
        Map<String, String> existing = new LinkedHashMap<>();
        Map<String, String> sources = new LinkedHashMap<>();
        a.pages.stream().filter(p -> p.status() == 200).forEach(p -> {
            existing.put(p.url(), p.title());
            sources.put(p.url(), p.text());
        });
        a.competitorPages.forEach(p -> sources.put(p.url(), p.text()));
        List<String> headings = a.competitorPages.stream().filter(p -> p.url().equals(rec.get("competitorUrl")))
                .flatMap(p -> p.headings().stream().map(Page.Heading::text)).toList();
        // expanding a page may legitimately reuse its own wording
        if ("expand_page".equals(rec.get("action"))) sources.remove((String) rec.get("url"));
        return ai.post("/brief", Map.of("topic", rec.get("title"), "intent", rec.get("intent"),
                "keywords", rec.get("keywords"), "existingPages", existing,
                "competitorHeadings", headings, "sources", sources));
    }

    private void stage(Analysis a, String stage) {
        a.stage = stage;
        store.save(a);
    }
}
