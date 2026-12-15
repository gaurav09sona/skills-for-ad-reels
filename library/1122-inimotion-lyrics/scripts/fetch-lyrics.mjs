#!/usr/bin/env node
/**
 * Zero-dependency LRCLIB official synced & plain lyrics fetcher.
 *
 * Usage:
 *   node scripts/fetch-lyrics.mjs "Song Title Artist Name"
 */
const query = process.argv.slice(2).join(" ").trim();
if (!query) {
  console.error('Usage: node scripts/fetch-lyrics.mjs "<song title> <artist>"');
  process.exit(1);
}

const url = `https://lrclib.net/api/search?q=${encodeURIComponent(query)}`;
const res = await fetch(url);
if (!res.ok) {
  console.error(`LRCLIB request failed (${res.status})`);
  process.exit(1);
}

const results = await res.json();
if (!Array.isArray(results) || results.length === 0) {
  console.log("No lyrics found on LRCLIB for:", query);
  process.exit(0);
}

const best = results.find((r) => r.syncedLyrics) || results[0];
console.log(`=== ${best.trackName} — ${best.artistName} (${best.duration}s) ===\n`);
if (best.syncedLyrics) {
  console.log(best.syncedLyrics);
} else {
  console.log(best.plainLyrics || "(Instrumental / no lyrics)");
}
