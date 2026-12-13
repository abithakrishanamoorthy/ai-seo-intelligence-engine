package com.seo.api;

import com.seo.crawler.UrlGuard;
import com.seo.model.Analysis;
import com.seo.model.Issue;
import com.seo.repo.Store;
import com.seo.scoring.Scorer;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.function.Supplier;
import java.util.stream.Collectors;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.ResourceAccessException;
import org.springframework.web.client.RestClientResponseException;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/api")
public class ApiController {
    private final Store store;
    private final AnalysisService service;
    private final Scorer scorer;
    private final AiClient ai;

    public ApiController(Store store, AnalysisService service, Scorer scorer, AiClient ai) {
        this.store = store;
        this.service = service;
        this.scorer = scorer;
        this.ai = ai;
    }

    public record NewAnalysis(String targetUrl, String competitorUrl, Map<String, Integer> volumes) {}

    public record StatusChange(String key, String status) {}

    public record Weights(Map<String, Double> intentValues, List<Analysis.PageValue> pageValues) {}

    @PostMapping("/analyses")
    public Map<String, String> start(@RequestBody NewAnalysis request) {
        Analysis a = new Analysis();
        a.id = UUID.randomUUID().toString();
        a.createdAt = Instant.now();
        a.targetUrl = url(request.targetUrl());
        if (request.competitorUrl() != null && !request.competitorUrl().isBlank())
            a.competitorUrl = url(request.competitorUrl());
        store.save(a);
        service.run(a, request.volumes() == null ? Map.of() : request.volumes());
        return Map.of("id", a.id);
    }

    /** History with what changed compared with the previous run of the same site. */
    @GetMapping("/analyses")
    public List<Map<String, Object>> history() {
        List<Analysis> all = store.all();
        List<Map<String, Object>> out = new ArrayList<>();
        for (int i = 0; i < all.size(); i++) {
            Analysis a = all.get(i);
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("id", a.id);
            row.put("createdAt", a.createdAt.toString());
            row.put("status", a.status);
            row.put("targetUrl", a.targetUrl);
            row.put("competitorUrl", a.competitorUrl);
            row.put("health", a.health);
            row.put("issues", a.issues.size());
            all.subList(i + 1, all.size()).stream()
                    .filter(p -> p.targetUrl.equals(a.targetUrl) && p.status.equals("done")).findFirst()
                    .ifPresent(previous -> {
                        Set<String> now = keys(a), before = keys(previous);
                        row.put("resolved", before.stream().filter(k -> !now.contains(k)).count());
                        row.put("introduced", now.stream().filter(k -> !before.contains(k)).count());
                        row.put("healthChange", a.health - previous.health);
                    });
            out.add(row);
        }
        return out;
    }

    @GetMapping("/analyses/{id}")
    public Analysis get(@PathVariable("id") String id) {
        Analysis a = store.find(id);
        if (a == null) throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Unknown analysis");
        return a;
    }

    @PutMapping("/analyses/{id}/issues")
    public Analysis status(@PathVariable("id") String id, @RequestBody StatusChange change) {
        Analysis a = get(id);
        if (change.status() == null || !List.of("open", "fixed", "ignored").contains(change.status()))
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "status must be open, fixed or ignored");
        for (Issue i : a.issues) if (i.key.equals(change.key())) i.status = change.status();
        store.setStatus(a.targetUrl, change.key(), change.status());
        scorer.score(a);
        store.save(a);
        return a;
    }

    @PutMapping("/analyses/{id}/weights")
    public Analysis weights(@PathVariable("id") String id, @RequestBody Weights weights) {
        Analysis a = get(id);
        if (weights.intentValues() != null) a.intentValues = new LinkedHashMap<>(weights.intentValues());
        if (weights.pageValues() != null) a.pageValues = new ArrayList<>(weights.pageValues());
        scorer.score(a);
        store.save(a);
        return a;
    }

    @PostMapping("/analyses/{id}/recommendations/{index}/brief")
    public Analysis brief(@PathVariable("id") String id, @PathVariable("index") int index) {
        Analysis a = get(id);
        if (index < 0 || index >= a.recommendations.size())
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Unknown recommendation");
        var rec = a.recommendations.get(index);
        rec.put("brief", callAi(() -> service.brief(a, rec)));
        store.save(a);
        return a;
    }

    @PostMapping("/evaluate")
    public Map<String, Object> evaluate(@RequestBody Map<String, Object> draft) {
        return callAi(() -> ai.post("/evaluate", draft));
    }

    @GetMapping(value = "/analyses/{id}/report", produces = "text/markdown;charset=UTF-8")
    public String report(@PathVariable("id") String id) {
        return Report.markdown(get(id));
    }

    private static Map<String, Object> callAi(Supplier<Map<String, Object>> call) {
        try {
            return call.get();
        } catch (RestClientResponseException e) {
            Map<?, ?> body = e.getResponseBodyAs(Map.class);
            Object detail = body == null ? null : body.get("detail");
            throw new ResponseStatusException(e.getStatusCode(), String.valueOf(detail));
        } catch (ResourceAccessException e) {
            throw new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, "The AI service is not reachable");
        }
    }

    private static String url(String value) {
        String normalized = value == null ? null
                : UrlGuard.normalize(value.contains("://") ? value : "https://" + value);
        if (normalized == null) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Invalid URL: " + value);
        return normalized;
    }

    private static Set<String> keys(Analysis a) {
        return a.issues.stream().map(i -> i.key).collect(Collectors.toSet());
    }
}
