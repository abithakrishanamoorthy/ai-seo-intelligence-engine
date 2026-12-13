package com.seo.crawler;

import com.microsoft.playwright.Browser;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Playwright;
import com.microsoft.playwright.options.WaitUntilState;

/** Headless Chromium for pages that only have content after JavaScript runs. Optional: failures are ignored. */
class Renderer implements AutoCloseable {
    private final boolean allowPrivate;
    private Playwright playwright;
    private Browser browser;
    private boolean broken;

    Renderer(boolean allowPrivate) {
        this.allowPrivate = allowPrivate;
    }

    String render(String url) {
        if (broken) return null;
        try {
            if (browser == null) {
                playwright = Playwright.create();
                browser = playwright.chromium().launch();
            }
            try (Page page = browser.newPage()) {
                page.route("**/*", route -> {
                    if (UrlGuard.allowed(route.request().url(), allowPrivate)) route.resume();
                    else route.abort();
                });
                page.navigate(url, new Page.NavigateOptions()
                        .setWaitUntil(WaitUntilState.NETWORKIDLE).setTimeout(15000));
                return page.content();
            }
        } catch (RuntimeException e) {
            broken = true;
            System.err.println("JavaScript rendering unavailable: " + e.getMessage());
            return null;
        }
    }

    @Override
    public void close() {
        if (playwright != null) playwright.close();
    }
}
