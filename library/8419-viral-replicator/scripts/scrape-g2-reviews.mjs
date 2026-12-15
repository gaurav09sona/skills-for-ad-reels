#!/usr/bin/env node
// Scrape G2 product reviews via headless Chromium.
// Usage:
//   node scrape-g2-reviews.mjs <G2_REVIEWS_URL> [--top 25] [--out path/to/raw-reviews.json]
//
// G2 has anti-bot protections. If blocked, writes blocked: true and exits non-zero
// so the calling skill knows to fall back to a fixture.

import { chromium } from "playwright";
import { mkdirSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";

const args = process.argv.slice(2);
if (!args[0] || args[0].startsWith("--")) {
    console.error("Usage: scrape-g2-reviews.mjs <URL> [--top 25] [--out path]");
    process.exit(2);
}

const URL_IN = args[0];
const argMap = Object.fromEntries(
    args.slice(1).reduce((acc, a, i, arr) => {
        if (a.startsWith("--")) acc.push([a.slice(2), arr[i + 1]]);
        return acc;
    }, []),
);
const TOP = parseInt(argMap.top || "25", 10);

const slugFromUrl = (u) => {
    const m = u.match(/\/products\/([^/?#]+)/);
    return (m && m[1]) || "product";
};

const today = new Date().toISOString().slice(0, 10);
const OUT = resolve(argMap.out || `output/viral-replicator/${slugFromUrl(URL_IN)}-reviews-${today}/raw-reviews.json`);

async function main() {
    mkdirSync(dirname(OUT), { recursive: true });
    const browser = await chromium.launch({ headless: true });
    const ctx = await browser.newContext({
        userAgent:
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
        viewport: { width: 1440, height: 900 },
    });
    const page = await ctx.newPage();

    let result = {
        url: URL_IN,
        fetched_at: new Date().toISOString(),
        product_slug: slugFromUrl(URL_IN),
        blocked: false,
        review_count: 0,
        reviews: [],
        notes: [],
    };

    try {
        await page.goto(URL_IN, { waitUntil: "domcontentloaded", timeout: 30000 });
        await page.waitForTimeout(3000);

        const blockedSignals = await page.evaluate(() => {
            const t = document.body?.innerText || "";
            return /Pardon Our Interruption|Just a moment|Verifying you are human|Cloudflare|Access denied/i.test(t);
        });

        if (blockedSignals) {
            result.blocked = true;
            result.notes.push("G2 anti-bot challenge detected. Recommend fixture fallback.");
        } else {
            const reviews = await page.$$eval(
                "[itemprop='review'], article[class*='review']",
                (cards, top) => {
                    return cards.slice(0, top).map((card) => {
                        const text = (card.innerText || "").trim();
                        const ratingEl = card.querySelector("[itemprop='ratingValue'], [class*='stars']");
                        const ratingText = ratingEl?.getAttribute("content") || ratingEl?.innerText || null;
                        const authorEl = card.querySelector("[itemprop='author'], [class*='reviewer-name']");
                        const author = authorEl?.innerText?.trim() || "Verified User";
                        const titleEl = card.querySelector("[itemprop='name'], h3, h4");
                        const title = titleEl?.innerText?.trim() || null;

                        const blocks = text.split("\n").map((l) => l.trim()).filter(Boolean);
                        const likeBest = grab(blocks, /What do you like best/i);
                        const dislike = grab(blocks, /What do you dislike/i);
                        const recommendations = grab(blocks, /What problems is .* solving/i);
                        const role = grab(blocks, /\b(CEO|Founder|Owner|Director|Manager|Marketing|Producer|Editor|Engineer)\b/i, true);
                        const companySize = grab(blocks, /(Small-Business|Mid-Market|Enterprise|employees)/i, true);

                        return { author, title, rating: ratingText, role, company_size: companySize, like_best: likeBest, dislike, problems_solved: recommendations };
                    });

                    function grab(lines, re, asLine = false) {
                        const idx = lines.findIndex((l) => re.test(l));
                        if (idx === -1) return null;
                        if (asLine) return lines[idx];
                        return (lines[idx + 1] || "").slice(0, 600) || null;
                    }
                },
                TOP,
            );

            result.reviews = reviews;
            result.review_count = reviews.length;

            if (reviews.length === 0) {
                result.notes.push("No reviews matched the expected DOM selectors. G2 may have changed layout.");
            }
        }
    } catch (err) {
        result.blocked = true;
        result.notes.push(`Navigation/scrape error: ${err.message}`);
    } finally {
        await browser.close();
    }

    writeFileSync(OUT, JSON.stringify(result, null, 2));
    console.log(`Wrote ${result.review_count} reviews to ${OUT}${result.blocked ? "  (BLOCKED)" : ""}`);
    process.exit(result.blocked ? 3 : 0);
}

main().catch((err) => {
    console.error("scrape-g2-reviews failed:", err.message);
    process.exit(1);
});
