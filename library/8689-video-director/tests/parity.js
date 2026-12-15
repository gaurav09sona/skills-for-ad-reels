// Prints JSON {slug: {model: {prompt, negative, notes, errors, warns}}} from site/builder.js, for tests/test_site.py.
const fs = require("fs"), path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "docs", "index.html"), "utf8");
const m = html.match(/<script type="application\/json" id="vd-data">([\s\S]*?)<\/script>/);
const data = JSON.parse(m[1].replace(/<\\\//g, "</"));
const b = require("../site/builder.js");
b.setData(data);
const out = {};
for (const [slug, board] of Object.entries(data.examples)) {
  out[slug] = {};
  for (const k of data.order) {
    const r = b.render(board, k), c = b.checkBoard(board, k);
    out[slug][k] = { prompt: r.prompt, negative: r.negative, notes: r.notes, errors: c.errors, warns: c.warns };
  }
}
process.stdout.write(JSON.stringify(out));
