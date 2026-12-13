package com.seo;

import static org.junit.jupiter.api.Assertions.*;

import com.seo.audit.Auditor;
import com.seo.crawler.CrawlResult;
import com.seo.crawler.Crawler;
import com.seo.crawler.RobotsRules;
import com.seo.crawler.UrlGuard;
import com.seo.model.Analysis;
import com.seo.model.Issue;
import com.seo.scoring.Scorer;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** Crawls the demo target shop (its sitemap names port 8001, so the test serves it there or rewrites it). */
class SeoTest {
    static HttpServer server;
    static String base;
    static CrawlResult crawl;
    static List<Issue> issues;

    @BeforeAll
    static void serveDemoSite() throws IOException {
        Path root = Path.of("../demo/sites/target").toAbsolutePath().normalize();
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        base = "http://localhost:" + server.getAddress().getPort();
        server.createContext("/", exchange -> {
            String path = exchange.getRequestURI().getPath();
            Path file = root.resolve(path.equals("/") ? "index.html" : path.substring(1)).normalize();
            if (file.startsWith(root) && Files.isRegularFile(file)) {
                byte[] body = Files.readString(file).replace("http://localhost:8001", base).getBytes();
                exchange.getResponseHeaders().add("Content-Type", file.toString().endsWith(".html") ? "text/html" : "text/plain");
                exchange.sendResponseHeaders(200, body.length);
                exchange.getResponseBody().write(body);
            } else {
                exchange.sendResponseHeaders(404, -1);
            }
            exchange.close();
        });
        server.createContext("/js", exchange -> {
            byte[] body = ("<html><head><title>Script page</title></head><body><div id=a></div><script>"
                    + "document.getElementById('a').innerHTML='<h1>Rendered heading</h1>'</script></body></html>").getBytes();
            exchange.getResponseHeaders().add("Content-Type", "text/html");
            exchange.sendResponseHeaders(200, body.length);
            exchange.getResponseBody().write(body);
            exchange.close();
        });
        server.start();
        crawl = new Crawler(true, false, 50, 0).crawl(base);
        issues = new Auditor().audit(crawl);
    }

    @AfterAll
    static void stop() {
        server.stop(0);
    }

    private Set<String> pagesWith(String type) {
        return issues.stream().filter(i -> i.type.equals(type)).map(i -> i.url.substring(base.length()))
                .collect(Collectors.toSet());
    }

    @Test
    void crawlerExtractsPageData() {
        var home = crawl.pages().get(0);
        assertTrue(home.title().startsWith("BrewLeaf Tea Shop"));
        assertFalse(home.metaDescription().isEmpty());
        assertEquals(2, home.images().size());
        assertTrue(home.headings().stream().anyMatch(h -> h.level() == 1));
        assertTrue(home.links().contains(base + "/green-tea.html"));
        assertFalse(crawl.pages().stream().anyMatch(p -> p.url().contains("/private/")), "robots.txt must be honoured");
    }

    @Test
    void javascriptContentIsRendered() {
        var page = new Crawler(true, true, 1, 0).crawl(base + "/js").pages().get(0);
        assertTrue(page.rendered(), "needs the Playwright Chromium download");
        assertEquals("Rendered heading", page.headings().get(0).text());
    }

    @Test
    void auditFindsSeededFaults() {
        assertEquals(Set.of("/"), pagesWith("broken_link"));
        assertEquals(Set.of("/"), pagesWith("blocked_by_robots"));
        assertEquals(Set.of("/"), pagesWith("missing_alt"));
        assertEquals(Set.of("/offers.html"), pagesWith("noindex"));
        assertEquals(Set.of("/about.html"), pagesWith("missing_h1"));
        assertEquals(Set.of("/about.html"), pagesWith("heading_skip"));
        assertEquals(Set.of("/green-tea.html"), pagesWith("missing_description"));
        assertEquals(Set.of("/green-tea.html", "/black-tea.html"), pagesWith("duplicate_title"));
        assertEquals(Set.of("/gift-boxes.html"), pagesWith("orphan_page"));
    }

    @Test
    void prioritiesAreOrderedAndFixingRaisesHealth() {
        Analysis a = new Analysis();
        a.pages = crawl.pages();
        a.issues = new Auditor().audit(crawl);
        Scorer scorer = new Scorer();
        scorer.score(a);
        assertEquals("broken_link", a.issues.get(0).type);
        for (int i = 1; i < a.issues.size(); i++)
            assertTrue(a.issues.get(i - 1).priority >= a.issues.get(i).priority);
        int before = a.health;
        a.issues.get(0).status = "fixed";
        scorer.score(a);
        assertTrue(a.health > before);
    }

    @Test
    void userPageValueChangesPriority() {
        Analysis a = new Analysis();
        a.pages = crawl.pages();
        a.issues = new Auditor().audit(crawl);
        Scorer scorer = new Scorer();
        scorer.score(a);
        Issue noindex = a.issues.stream().filter(i -> i.type.equals("noindex")).findFirst().orElseThrow();
        double before = noindex.priority;
        a.pageValues = List.of(new Analysis.PageValue(noindex.url, 1.0));
        scorer.score(a);
        assertTrue(noindex.priority > before);
    }

    @Test
    void robotsLongestRuleWins() {
        RobotsRules rules = RobotsRules.parse("User-agent: *\nDisallow: /a/\nAllow: /a/public\nDisallow: /*.pdf$");
        assertFalse(rules.allows("/a/secret"));
        assertTrue(rules.allows("/a/public"));
        assertFalse(rules.allows("/file.pdf"));
        assertTrue(rules.allows("/file.pdf?x=1"));
    }

    @Test
    void privateAndNonHttpAddressesAreRefused() {
        assertFalse(UrlGuard.allowed("http://127.0.0.1/", false));
        assertFalse(UrlGuard.allowed("http://192.168.0.1/", false));
        assertFalse(UrlGuard.allowed("http://169.254.169.254/", false));
        assertFalse(UrlGuard.allowed("file:///etc/passwd", true));
        assertThrows(IllegalArgumentException.class, () -> new Crawler(false, false, 5, 0).crawl(base));
    }
}
