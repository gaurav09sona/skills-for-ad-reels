#!/usr/bin/env node
// Fetch an Instagram / TikTok / YouTube Short post via headless Chromium.
// Usage:
//   node fetch-ig-post.mjs <URL> [--out path/to/raw-post.json]
//
// Best-effort scrape. Instagram aggressively blocks headless browsers — if blocked,
// the script writes a partial result with reason: "blocked" and exits non-zero so
// the calling skill knows to fall back to the fixture.

import { chromium } from "playwright";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";

const args = process.argv.slice(2);
if (!args[0] || args[0].startsWith("--")) {
    console.error("Usage: fetch-ig-post.mjs <URL> [--out path]");
    process.exit(2);
}

const URL_IN = args[0];
const argMap = Object.fromEntries(
    args.slice(1).reduce((acc, a, i, arr) => {
        if (a.startsWith("--")) acc.push([a.slice(2), arr[i + 1]]);
        return acc;
    }, []),
);

const slugFromUrl = (u) => {
    const m = u.match(/\/p\/([^/?#]+)|\/reel\/([^/?#]+)|\/shorts\/([^/?#]+)|\/video\/([^/?#]+)/);
    return (m && (m[1] || m[2] || m[3] || m[4])) || "post";
};

const today = new Date().toISOString().slice(0, 10);
const OUT = resolve(argMap.out || `output/viral-replicator/${slugFromUrl(URL_IN)}-${today}/raw-post.json`);

async function main() {
    mkdirSync(dirname(OUT), { recursive: true });
    const browser = await chromium.launch({ headless: true });
    const ctx = await browser.newContext({
        userAgent:
            "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
        viewport: { width: 390, height: 844 },
        deviceScaleFactor: 3,
    });
    const page = await ctx.newPage();

    let result = {
        url: URL_IN,
        fetched_at: new Date().toISOString(),
        platform: detectPlatform(URL_IN),
        blocked: false,
        caption: null,
        hashtags: [],
        on_screen_text: [],
        video_poster_url: null,
        duration_seconds: null,
        engagement: { likes: null, comments: null, views: null },
        author: null,
        notes: [],
    };

    try {
        await page.goto(URL_IN, { waitUntil: "domcontentloaded", timeout: 30000 });
        await page.waitForTimeout(2500);

        const blockedSignals = await page.evaluate(() => {
            const t = document.body?.innerText || "";
            return /Log in|See more from|Restricted|This page isn't available|We restrict access/i.test(t);
        });

        if (blockedSignals) {
            result.blocked = true;
            result.notes.push("Page rendered a login wall or restriction notice. Falling back is recommended.");
        } else {
            // Caption — IG/TikTok both stash it in og:description.
            const ogDesc = await page.locator('meta[property="og:description"]').first().getAttribute("content").catch(() => null);
            const ogImage = await page.locator('meta[property="og:image"]').first().getAttribute("content").catch(() => null);
            const ogTitle = await page.locator('meta[property="og:title"]').first().getAttribute("content").catch(() => null);
            const ogVideo = await page.locator('meta[property="og:video"]').first().getAttribute("content").catch(() => null);
            const ogVideoDuration = await page
                .locator('meta[property="video:duration"]')
                .first()
                .getAttribute("content")
                .catch(() => null);

            result.caption = ogDesc;
            result.video_poster_url = ogImage;
            result.author = ogTitle;
            if (ogVideoDuration) result.duration_seconds = parseFloat(ogVideoDuration);

            if (ogDesc) {
                result.hashtags = Array.from(ogDesc.matchAll(/#[A-Za-z0-9_]+/g)).map((m) => m[0]);
                const likesMatch = ogDesc.match(/([\d,.]+[KMB]?)\s*(likes|Likes)/);
                const commentsMatch = ogDesc.match(/([\d,.]+[KMB]?)\s*(comments|Comments)/);
                if (likesMatch) result.engagement.likes = likesMatch[1];
                if (commentsMatch) result.engagement.comments = commentsMatch[1];
            }

            if (!result.video_poster_url && ogVideo) {
                result.video_poster_url = ogVideo;
            }
        }
    } catch (err) {
        result.blocked = true;
        result.notes.push(`Navigation/scrape error: ${err.message}`);
    } finally {
        await browser.close();
    }

    writeFileSync(OUT, JSON.stringify(result, null, 2));
    console.log(`Wrote ${OUT}${result.blocked ? "  (BLOCKED — recommend fixture fallback)" : ""}`);
    process.exit(result.blocked ? 3 : 0);
}

function detectPlatform(u) {
    if (/instagram\.com/.test(u)) return "instagram";
    if (/tiktok\.com/.test(u)) return "tiktok";
    if (/youtube\.com\/shorts/.test(u)) return "youtube_shorts";
    return "unknown";
}

main().catch((err) => {
    console.error("fetch-ig-post failed:", err.message);
    process.exit(1);
});
