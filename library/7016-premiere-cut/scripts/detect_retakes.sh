#!/usr/bin/env bash
# Ask Claude which utterances are abandoned takes.
#
#   ./detect_retakes.sh <utts.json> <out.json>
#
# Runs through the `claude -p` CLI on the Max plan rather than the API — bulk
# LLM work is billed by subscription there, not per token.
set -u

src="${1:?usage: detect_retakes.sh <utts.json> <out.json>}"
dst="${2:?usage: detect_retakes.sh <utts.json> <out.json>}"

read -r -d '' PROMPT <<'EOF'
You are helping edit a talking-head video ad. The speaker records a line, makes a
mistake, and simply says it again from the top until it comes out right. Only the
LAST attempt is kept; every earlier attempt gets cut.

Below is the transcript split into numbered utterances with start/end times in
seconds. Identify every group of repeated attempts at the same content.

Rules:
- A "take group" is 2+ attempts at substantially the SAME content, close together in time.
- Within a group the LAST attempt is the keeper. Every earlier attempt is deleted.
- A take can span SEVERAL consecutive utterances (a whole paragraph re-recorded).
  Group the whole run, not just one sentence.
- An attempt that stops mid-sentence, or trails off, is always an abandoned take.
- Do NOT delete something just because it repeats a word or a phrase. Real scripts
  repeat phrases for emphasis, and callbacks to an earlier point are intentional.
  Only group things that are clearly the speaker RESTARTING the same line.
- If a later attempt is clearly worse or incomplete and an earlier one is complete,
  still keep the LAST complete attempt, and say so in the reason.
- When unsure, DO NOT delete. Leaving a retake in costs a re-watch; deleting real
  content loses the take forever.

Return ONLY a JSON object, no prose, no markdown fence:

{"groups": [
  {"delete": [0,1,2,3,4,5,6,7,8,9], "keep": [10,11,12,13],
   "reason": "four attempts at the 'seen our ads before' opener, last one is clean"}
]}

"delete" and "keep" are arrays of utterance indices. Every index you list must
appear in the input. Indices not mentioned anywhere are left untouched.

TRANSCRIPT:
EOF

BODY=$(python3 - "$src" <<'PY'
import json, sys
for u in json.load(open(sys.argv[1])):
    print(f"[{u['i']}] {u['start']:.2f}-{u['end']:.2f} {u['text']}")
PY
)

printf '%s\n%s\n' "$PROMPT" "$BODY" \
  | claude -p --model claude-opus-5 > "$dst.raw" 2>"$dst.err"

# strip a markdown fence if the model added one anyway
python3 - "$dst.raw" "$dst" <<'PY'
import json, re, sys
raw = open(sys.argv[1]).read().strip()
raw = re.sub(r"^```(?:json)?|```$", "", raw, flags=re.M).strip()
m = re.search(r"\{.*\}", raw, re.S)
if not m:
    sys.exit(f"no JSON in model output (first 300 chars): {raw[:300]!r}")
doc = json.loads(m.group(0))
groups = doc.get("groups", [])
json.dump(doc, open(sys.argv[2], "w"), indent=1)
ndel = sum(len(g.get("delete", [])) for g in groups)
print(f"{sys.argv[2]}: {len(groups)} take groups, {ndel} utterances to cut")
PY
