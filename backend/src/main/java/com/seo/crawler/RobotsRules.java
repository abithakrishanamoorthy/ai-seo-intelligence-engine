package com.seo.crawler;

import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/** The "User-agent: *" group of robots.txt. The longest matching rule wins. */
public class RobotsRules {
    private record Rule(boolean allow, String path) {}

    private final List<Rule> rules = new ArrayList<>();
    public final List<String> sitemaps = new ArrayList<>();

    public static RobotsRules parse(String body) {
        RobotsRules result = new RobotsRules();
        boolean applies = false;
        boolean inAgents = false;
        for (String raw : body.split("\\R")) {
            String line = raw.replaceAll("#.*", "").trim();
            int colon = line.indexOf(':');
            if (colon < 0) continue;
            String field = line.substring(0, colon).trim().toLowerCase();
            String value = line.substring(colon + 1).trim();
            if (field.equals("user-agent")) {
                applies = (inAgents && applies) || value.equals("*");
                inAgents = true;
                continue;
            }
            inAgents = false;
            if (field.equals("sitemap")) result.sitemaps.add(value);
            else if (applies && !value.isEmpty() && (field.equals("allow") || field.equals("disallow")))
                result.rules.add(new Rule(field.equals("allow"), value));
        }
        return result;
    }

    public boolean allows(String pathAndQuery) {
        Rule best = null;
        for (Rule r : rules) {
            boolean anchored = r.path().endsWith("$");
            String p = anchored ? r.path().substring(0, r.path().length() - 1) : r.path();
            String regex = Pattern.quote(p).replace("*", "\\E.*\\Q") + (anchored ? "" : ".*");
            if (pathAndQuery.matches(regex) && (best == null || r.path().length() > best.path().length())) best = r;
        }
        return best == null || best.allow();
    }
}
