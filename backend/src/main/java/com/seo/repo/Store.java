package com.seo.repo;

import com.seo.model.Analysis;
import java.util.List;
import java.util.Map;

public interface Store {
    void save(Analysis analysis);

    Analysis find(String id);

    /** Newest first. */
    List<Analysis> all();

    /** Issue statuses survive re-runs: issue key -> status, per target site. */
    Map<String, String> statuses(String target);

    void setStatus(String target, String key, String status);
}
