package com.seo.crawler;

import com.seo.model.Page;
import java.util.LinkedHashSet;
import java.util.List;
import org.jsoup.Jsoup;
import org.jsoup.nodes.Document;

public final class PageParser {
    private static final int MAX_TEXT = 8000;

    private PageParser() {}

    public static Page parse(String url, int status, String redirectedTo, int depth, String html, boolean rendered) {
        Document doc = Jsoup.parse(html, redirectedTo == null ? url : redirectedTo);
        List<Page.Heading> headings = doc.select("h1,h2,h3,h4,h5,h6").stream()
                .map(h -> new Page.Heading(h.tagName().charAt(1) - '0', h.text())).toList();
        List<Page.Image> images = doc.select("img").stream()
                .map(i -> new Page.Image(i.absUrl("src"), i.hasAttr("alt") ? i.attr("alt") : null)).toList();
        LinkedHashSet<String> links = new LinkedHashSet<>();
        doc.select("a[href]").forEach(a -> {
            String link = UrlGuard.normalize(a.absUrl("href"));
            if (link != null) links.add(link);
        });
        String title = doc.title();
        String description = doc.select("meta[name=description]").attr("content").trim();
        String canonical = doc.select("link[rel=canonical]").attr("abs:href");
        String robots = doc.select("meta[name=robots]").attr("content").toLowerCase();
        // navigation and footers repeat on every page and would pollute keywords
        doc.select("script,style,noscript,nav,header,footer").remove();
        String text = String.join("\n", doc.body().select("h1,h2,h3,h4,h5,h6,p,li,td,blockquote").stream()
                .map(e -> e.text().matches(".*[.!?]$") ? e.text() : e.text() + ".").toList());
        if (text.isBlank()) text = doc.body().text();
        if (text.length() > MAX_TEXT) text = text.substring(0, MAX_TEXT);
        return new Page(url, status, redirectedTo, depth, title, description, canonical, robots,
                headings, images, List.copyOf(links), text, rendered);
    }
}
