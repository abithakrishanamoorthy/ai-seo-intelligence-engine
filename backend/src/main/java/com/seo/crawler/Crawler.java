package com.seo.crawler;

import com.seo.model.Page;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;
import org.jsoup.Jsoup;
import org.jsoup.parser.Parser;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

/** Breadth-first crawl of one site, honouring robots.txt, then any sitemap URLs that no link reached. */
@Service
public class Crawler {
    private static final String AGENT = "SeoIntelligenceBot/1.0";
    private static final int MAX_REDIRECTS = 5;

    private final boolean allowPrivate;
    private final boolean renderJs;
    private final int maxPages;
    private final long delayMs;
    private final HttpClient http = HttpClient.newBuilder()
            .followRedirects(HttpClient.Redirect.NEVER).connectTimeout(Duration.ofSeconds(10)).build();

    public Crawler(@Value("${seo.allow-private}") boolean allowPrivate, @Value("${seo.render-js}") boolean renderJs,
                   @Value("${seo.max-pages}") int maxPages, @Value("${seo.delay-ms}") long delayMs) {
        this.allowPrivate = allowPrivate;
        this.renderJs = renderJs;
        this.maxPages = maxPages;
        this.delayMs = delayMs;
    }

    private record Fetched(int status, String finalUrl, String type, String body) {}

    private record Next(String url, int depth) {}

    /** Redirects are followed by hand so every hop is checked against the URL guard. */
    private Fetched fetch(String url) {
        String current = url;
        try {
            for (int hop = 0; hop <= MAX_REDIRECTS; hop++) {
                if (!UrlGuard.allowed(current, allowPrivate)) break;
                var request = HttpRequest.newBuilder(URI.create(current))
                        .header("User-Agent", AGENT).timeout(Duration.ofSeconds(15)).build();
                var response = http.send(request, HttpResponse.BodyHandlers.ofString());
                var location = response.headers().firstValue("location");
                if (response.statusCode() / 100 == 3 && location.isPresent()) {
                    String next = UrlGuard.normalize(URI.create(current).resolve(location.get()).toString());
                    if (next == null) break;
                    current = next;
                    continue;
                }
                return new Fetched(response.statusCode(), current,
                        response.headers().firstValue("content-type").orElse(""), response.body());
            }
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        } catch (IOException | IllegalArgumentException e) {
            // unreachable or malformed: reported as status 0
        }
        return new Fetched(0, current, "", "");
    }

    public CrawlResult crawl(String startUrl) {
        String start = UrlGuard.normalize(startUrl);
        if (start == null || !UrlGuard.allowed(start, allowPrivate))
            throw new IllegalArgumentException("Only public http/https URLs can be crawled: " + startUrl);
        Fetched home = fetch(start);
        if (home.status() != 200) throw new IllegalArgumentException(start + " answered with status " + home.status());
        String origin = origin(home.finalUrl());

        Fetched robotsFile = fetch(origin + "/robots.txt");
        RobotsRules robots = RobotsRules.parse(robotsFile.status() == 200 ? robotsFile.body() : "");
        Set<String> sitemapUrls = sitemap(robots, origin);

        List<Page> pages = new ArrayList<>();
        Set<String> blocked = new LinkedHashSet<>();
        Set<String> seen = new HashSet<>(List.of(start));
        ArrayDeque<Next> queue = new ArrayDeque<>(List.of(new Next(start, 0)));
        ArrayDeque<String> fromSitemap = new ArrayDeque<>(sitemapUrls);

        try (Renderer renderer = new Renderer(allowPrivate)) {
            while (pages.size() < maxPages) {
                Next next = queue.poll();
                if (next == null) {
                    String url = fromSitemap.poll();
                    if (url == null) break;
                    if (!seen.add(url)) continue;
                    next = new Next(url, -1);
                }
                if (!allowedByRobots(robots, next.url())) {
                    blocked.add(next.url());
                    continue;
                }
                Fetched f = fetch(next.url());
                String redirected = f.finalUrl().equals(next.url()) ? null : f.finalUrl();
                if (f.status() != 200) {
                    pages.add(Page.failed(next.url(), f.status(), next.depth()));
                } else if (f.type().contains("html") && origin(f.finalUrl()).equals(origin)) {
                    Page page = PageParser.parse(next.url(), 200, redirected, next.depth(), f.body(), false);
                    if (renderJs && page.text().split("\\s+").length < 50 && f.body().contains("<script")) {
                        String html = renderer.render(f.finalUrl());
                        if (html != null)
                            page = PageParser.parse(next.url(), 200, redirected, next.depth(), html, true);
                    }
                    pages.add(page);
                    for (String link : page.links()) {
                        if (origin(link).equals(origin) && seen.add(link))
                            queue.add(new Next(link, next.depth() < 0 ? -1 : next.depth() + 1));
                    }
                }
                pause();
            }
        }
        return new CrawlResult(pages, blocked, sitemapUrls);
    }

    private Set<String> sitemap(RobotsRules robots, String origin) {
        Set<String> urls = new LinkedHashSet<>();
        List<String> files = robots.sitemaps.isEmpty() ? List.of(origin + "/sitemap.xml") : robots.sitemaps;
        for (String file : files) {
            Fetched f = fetch(file);
            if (f.status() != 200) continue;
            for (var loc : Jsoup.parse(f.body(), "", Parser.xmlParser()).select("url > loc")) {
                String url = UrlGuard.normalize(loc.text());
                if (url != null && origin(url).equals(origin)) urls.add(url);
            }
        }
        return urls;
    }

    private static boolean allowedByRobots(RobotsRules robots, String url) {
        URI u = URI.create(url);
        return robots.allows(u.getRawPath() + (u.getRawQuery() == null ? "" : "?" + u.getRawQuery()));
    }

    static String origin(String url) {
        URI u = URI.create(url);
        return u.getScheme() + "://" + u.getAuthority();
    }

    private void pause() {
        try {
            Thread.sleep(delayMs);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
