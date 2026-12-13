package com.seo.repo;

import com.seo.model.Analysis;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.data.annotation.Id;
import org.springframework.data.domain.Sort;
import org.springframework.data.mongodb.core.MongoTemplate;
import org.springframework.data.mongodb.core.query.Criteria;
import org.springframework.data.mongodb.core.query.Query;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!memory")
public class MongoStore implements Store {
    @org.springframework.data.mongodb.core.mapping.Document("issueStatus")
    public record IssueStatus(@Id String id, String target, String key, String status) {}

    private final MongoTemplate mongo;

    public MongoStore(MongoTemplate mongo) {
        this.mongo = mongo;
    }

    public void save(Analysis analysis) {
        mongo.save(analysis);
    }

    public Analysis find(String id) {
        return mongo.findById(id, Analysis.class);
    }

    public List<Analysis> all() {
        Query query = new Query().with(Sort.by(Sort.Direction.DESC, "createdAt")).limit(50);
        query.fields().exclude("pages", "competitorPages", "keywords", "clusters", "links", "quality", "recommendations");
        return mongo.find(query, Analysis.class);
    }

    public Map<String, String> statuses(String target) {
        Map<String, String> out = new LinkedHashMap<>();
        mongo.find(Query.query(Criteria.where("target").is(target)), IssueStatus.class)
                .forEach(s -> out.put(s.key(), s.status()));
        return out;
    }

    public void setStatus(String target, String key, String status) {
        mongo.save(new IssueStatus(target + "|" + key, target, key, status));
    }
}
