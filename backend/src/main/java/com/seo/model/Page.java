package com.seo.model;

import java.util.List;

/** Everything extracted from one URL. depth -1 means it was only found through the sitemap. */
public record Page(String url, int status, String redirectedTo, int depth, String title, String metaDescription,
                   String canonical, String robots, List<Heading> headings, List<Image> images, List<String> links,
                   String text, boolean rendered) {

    public record Heading(int level, String text) {}

    /** alt is null when the attribute is absent; empty alt is valid for decorative images. */
    public record Image(String src, String alt) {}

    public static Page failed(String url, int status, int depth) {
        return new Page(url, status, null, depth, "", "", "", "", List.of(), List.of(), List.of(), "", false);
    }
}
