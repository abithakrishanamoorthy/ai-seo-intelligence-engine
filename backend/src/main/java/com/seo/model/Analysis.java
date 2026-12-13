package com.seo.model;

import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.data.annotation.Id;
import org.springframework.data.mongodb.core.mapping.Document;

@Document("analyses")
public class Analysis {
    @Id
    public String id;
    public Instant createdAt;
    public String status = "running";   // running | done | failed
    public String stage = "queued";
    public String error;
    public String targetUrl;
    public String competitorUrl;
    public int health;
    public List<Page> pages = new ArrayList<>();
    public List<Page> competitorPages = new ArrayList<>();
    public List<Issue> issues = new ArrayList<>();
    public List<Map<String, Object>> keywords = new ArrayList<>();
    public List<Map<String, Object>> clusters = new ArrayList<>();
    public List<Map<String, Object>> recommendations = new ArrayList<>();
    public List<Map<String, Object>> links = new ArrayList<>();
    public List<Map<String, Object>> quality = new ArrayList<>();
    public Map<String, Double> intentValues = new LinkedHashMap<>();
    public List<PageValue> pageValues = new ArrayList<>();   // a list because URLs contain dots

    public record PageValue(String url, double value) {}
}
