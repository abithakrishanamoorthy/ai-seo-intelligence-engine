package com.seo.crawler;

import com.seo.model.Page;
import java.util.List;
import java.util.Set;

public record CrawlResult(List<Page> pages, Set<String> blocked, Set<String> sitemapUrls) {}
