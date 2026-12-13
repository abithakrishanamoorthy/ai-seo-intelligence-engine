package com.seo.crawler;

import java.net.InetAddress;
import java.net.URI;
import java.util.Locale;

public final class UrlGuard {
    private UrlGuard() {}

    /** Absolute http(s) URL without fragment, or null. */
    public static String normalize(String url) {
        try {
            URI u = URI.create(url.trim().replace(" ", "%20"));
            String scheme = u.getScheme() == null ? "" : u.getScheme().toLowerCase(Locale.ROOT);
            if (!(scheme.equals("http") || scheme.equals("https")) || u.getHost() == null) return null;
            String path = u.getRawPath() == null || u.getRawPath().isEmpty() ? "/" : u.getRawPath();
            String port = u.getPort() < 0 ? "" : ":" + u.getPort();
            String query = u.getRawQuery() == null ? "" : "?" + u.getRawQuery();
            return scheme + "://" + u.getHost().toLowerCase(Locale.ROOT) + port + path + query;
        } catch (IllegalArgumentException e) {
            return null;
        }
    }

    public static boolean allowed(String url, boolean allowPrivate) {
        String normalized = normalize(url);
        if (normalized == null) return false;
        if (allowPrivate) return true;
        try {
            for (InetAddress a : InetAddress.getAllByName(URI.create(normalized).getHost())) {
                byte first = a.getAddress()[0];
                if (a.isLoopbackAddress() || a.isAnyLocalAddress() || a.isLinkLocalAddress()
                        || a.isSiteLocalAddress() || a.isMulticastAddress()
                        || (a.getAddress().length == 16 && (first & 0xfe) == 0xfc)) return false;
            }
            return true;
        } catch (java.net.UnknownHostException e) {
            return false;
        }
    }
}
