package com.seo.repo;

import com.seo.model.Analysis;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

/** For trying the app without MongoDB; everything is lost on restart. */
@Repository
@Profile("memory")
public class MemoryStore implements Store {
    private final Map<String, Analysis> analyses = new ConcurrentHashMap<>();
    private final Map<String, Map<String, String>> statuses = new ConcurrentHashMap<>();

    public void save(Analysis a) {
        analyses.put(a.id, a);
    }

    public Analysis find(String id) {
        return analyses.get(id);
    }

    public List<Analysis> all() {
        return analyses.values().stream().sorted(Comparator.comparing((Analysis a) -> a.createdAt).reversed()).toList();
    }

    public Map<String, String> statuses(String target) {
        return statuses.getOrDefault(target, Map.of());
    }

    public void setStatus(String target, String key, String status) {
        statuses.computeIfAbsent(target, t -> new ConcurrentHashMap<>()).put(key, status);
    }
}
