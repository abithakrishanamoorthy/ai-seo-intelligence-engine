package com.seo.model;

import java.util.Map;

public class Issue {
    public String key;
    public String type;
    public String url;
    public String detail;
    public int severity;   // 1..5
    public int effort;     // 1..5
    public String status = "open";
    public double priority;
    public Map<String, Object> factors;
    public String why;

    public Issue() {}

    public Issue(String type, String url, String detail, int severity, int effort) {
        this.type = type;
        this.url = url;
        this.detail = detail;
        this.severity = severity;
        this.effort = effort;
        this.key = type + "|" + url + "|" + detail;
    }
}
