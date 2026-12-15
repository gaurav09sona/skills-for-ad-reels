# How to explain: the teaching method

The visual style makes a video look like KodeKloud. **This file is what makes it teach.**
Write the explanation first, then animate it. A beautiful animation over an unclear script
is still an unclear video.

Sources, all paraphrased (no transcript text is reproduced here):
- KodeKloud's *System Design For Beginners* lesson notes (Load Balancers, Stateless vs
  Stateful, Caching, Message Queues, Sharding, CAP Theorem Without the Math, How a Request
  Actually Travels, Vertical vs Horizontal Scaling) and the Kubernetes cluster-architecture
  lessons (notes.kodekloud.com).
- KodeKloud video transcripts: *Kubernetes Ingress Explained Completely For Beginners* and
  *Design a URL Shortener Like Bitly*.
- 3Blue1Brown video transcripts: *But how does bitcoin actually work?*, *But what are Hamming
  codes?*, *But what is a neural network?*, *But what is the Fourier Transform?*,
  *Transformers, the tech behind LLMs* and *Vectors* (Essence of linear algebra, ch. 1).
  3b1b contributes ways of **motivating** an idea; keep KodeKloud's brisk **pacing**.

---

## The one rule

**Problem before solution.** In a discovery lesson, introduce a new component after the viewer has *seen* the
pain it fixes. KodeKloud doesn't open with "a load balancer distributes traffic"; it opens
with "your app now runs on ten servers, so which one answers when a user opens it?" The
load balancer then arrives as the answer to a question the viewer is already asking.

If you can't say what breaks without the thing, you're not ready to explain the thing.

---

## Choose a lesson shape

Start with a decision the viewer should be able to make. Write down their likely
first guess and the observation that could change it. Use one of these paths.

| Question | Sequence | Example |
|---|---|---|
| When does it help? | Baseline, controlled replay, counterexample, decision | Count database reads for repeated photos, then unique photos. |
| Why did that happen? | Symptom, competing guesses, inspect state, replay, fix | A like disappears. Compare the primary and replica before and after a delayed update. |
| How would we build it? | Goal, simplest design, stress test, smallest repair, new cost | Give each server equal turns, then vary the cost of one request. |
| How does it work? | Tiny input, predict one step, reveal the rule, vary the input | Place three keys on a ring and add one server. Which keys move? |

For longer lessons, repeat the relevant sequence when the next question arises.
Use the multi-part shapes below for organizing several components. Keep a familiar
actor or request across transitions. A short clip can focus on one surprising step.

### Make the evidence visible

1. **Trace one event.** Show the value a user sees and the state producing it.
   Ask a question with at least two plausible answers. Give all necessary facts.
2. **Freeze the decision.** Finish the spoken question, hold for two or three
   seconds with `self.predict()`, then move. Hide answers in titles and captions
   until the reveal. For a silent clip, put the question on screen.
3. **Run a fair comparison.** Hold the input fixed when changing the design.
   Reset initial state between trials. Then hold the design fixed and vary one
   assumption. Label invented timings as illustrative. Derive counts from events.
4. **Explain the cause.** Point to a specific difference. "The second request
   found A here, so this line stayed quiet." Name the technique once it is useful.
5. **Test the boundary.** Show a case where the obvious rule fails. Finish with a
   decision a viewer can use elsewhere and a new example they can reason through.

### Script critique

Read the draft as a skeptical beginner. For each weak beat, write the likely
question, identify the missing evidence, then rewrite the line or change the shot.
Keep this review internal unless requested.

- If removing a sentence leaves no evidence for its claim, show the missing state.
- If a title gives away a prediction, delay the title. If the viewer must guess an
  unstated assumption, supply it first.
- If a claim says "always" or "never", try to break it. Specify the workload,
  timing or failure conditions that make the claim true.
- If a visual merely repeats a label, use it to show cause, elapsed time or a
  count instead. Cut analogies that require more explanation than the mechanism.
- If the final question only tests vocabulary, change the workload or constraint
  and ask the viewer to make a decision. Give a way to check the answer.

## Techniques (the toolbox)

### 1. One running example that grows
KodeKloud runs the whole course on **one photo-sharing app** that grows from a single rented
server into a global system. Every lesson starts where the last one left off ("we added
two replicas… but what happens at fifty million users?"). Default to **"your photo app"**
unless the user's topic needs something else, and keep it across a series. Continuity means
the viewer only has to learn the *new* thing.

### 2. Plain words first, jargon second
Say what it *does* in everyday words, then attach the official name:
- "a load balancer is often **just a server** running software whose job is to forward each
  request to one of your app servers… this is a kind of *reverse proxy*."
- "a server is **just a computer in a data center** whose job is to answer requests."

Allow at most **one new term per beat**. Define each term the first time it is said, and
never put an undefined term in a caption or the recap.

### 3. An optional everyday analogy, mapped onto the picture
- IP address → a phone number; DNS → the internet's phone book
- Kubernetes worker nodes → cargo ships carrying containers; control plane → the control
  ship that plans and watches them; scheduler → the port cranes deciding where cargo goes
- Bandwidth → the width of the pipe; latency → how long one trip takes

Introduce the analogy **once**, show the mapping (the diagram element sits where the
analogy says), then drop it and use the real term. Don't stretch an analogy past what it
explains.

### 4. Named, specific actors
"Alan", "Server One", "Server Five", "shard 2", "photoapp.com". Never "a user",
"some server" or "node X" when you can name it. Specifics are easier to follow than
abstractions.

### 5. Small, concrete numbers, with the arithmetic said aloud
- "ten servers, a hundred requests, so about ten each"
- "a cache read takes under a millisecond; the database takes twenty to thirty"
- "Alan's ID is 10. Ten mod four is two, so Alan lives on shard 2. Add a fifth shard:
  ten mod five is zero, so Alan *moves*." (This shows the resharding pain as a calculation.)
- CPU "at 80 percent", feeds "loading slower". Use symptoms with numbers on them.

### 6. Trace one request before generalising
Follow a single request end to end (DNS lookup → load balancer → server → response) before
showing traffic in bulk. The general rule lands better after one concrete pass.

### 7. Contrast pairs to teach a trade-off
Give the same choice for two different kinds of data and let the answer flip:
- likes on a photo (1,000 vs 1,001 for a moment is fine) → favour **availability**
- a bank balance (spending the same $10 twice is not fine) → favour **consistency**

### 8. Kill the misconception out loud
"A common misconception is that a load balancer is special hardware. In practice…"
"To be clear: storing photos in a database does **not** make your server stateful."
Pre-empt the wrong mental model before it forms.

### 9. Questions as transitions
Move between beats with the question the viewer is about to ask:
"But what happens if one server dies?" / "So how does the app know which shard has Alan?" /
"Why not just buy a bigger server?" Each answer becomes the next beat.

### 10. Signpost and remind
"Let's pause the scaling story for a moment…", "Quick reminder: …", "We've solved reads.
Now writes." Tell viewers where they are. Re-explain a prerequisite in one line instead of
assuming it.

### 11. Show the naive version first
Show the obvious-but-wrong approach (resize the photo *inside* the upload request), let it
fail (the user waits or times out), then show the better design (hand the job to a queue).
The contrast *is* the explanation.

### 12. Always name the trade-off
Every fix gets a "pros / cons" or a "but…": sticky sessions hide the problem but bring back
single-server failure; replicas scale reads but not storage; queues decouple but deliver
*at least once*, so workers must be safe to repeat.

---

## Three shapes for multi-part topics

### A. The threat ladder (one misbehaving actor per rung)
Start from a version so simple it's obviously too trusting, then let a **named actor break
it in one specific way**. Each break forces exactly one new idea, and that idea is the
next component. Repeat until the real design stands.

*Shape (rate limiting):* one API, everyone welcome → "Bob's script sends 10,000 requests a
second and the database falls over" → a limit per user → "Bob makes a thousand accounts"
→ limit per IP or per API key → "now two servers each count Bob separately" → a shared
counter store. Every rung is a person doing one thing, not an abstract "what if".

Best for: security, consistency, consensus, rate limiting, auth, anything defined by
what it defends against.

### B. Pile-up, then collapse
Solve each small pain with the obvious local workaround, and **let the diagram visibly fill
up**: a DNS entry here, a proxy there, one load balancer per service, certificates
configured in three places. Then say the cost out loud (money, teams involved, config
spread everywhere) and ask what one place could own all of it. The new component appears
and the clutter **collapses into it**.

*Shape (Ingress):* app on a node port → users shouldn't type IPs (DNS) → or ports (a proxy)
→ a second service gets its own cloud load balancer (and its own bill) → routing by URL
needs yet another proxy → HTTPS, but configured where? → "wouldn't it be nicer if all of
this lived inside the cluster, as config?" → Ingress replaces the stack.

Best for: gateways, service meshes, Ingress, CDNs, platform tools, anything whose
value is "one place instead of many".

### C. The component tour (design-a-system videos)
Show the **whole finished architecture for a few seconds first** ("here's where we're
headed"), then dim it and build it piece by piece. For each piece, use the same four
steps:

1. **The need**, as a problem in *this* system: "our app has to remember which short code
   belongs to which long URL."
2. **The naive option, and why not**: "a regular SQL server works, but you'd pay for it
   all night while nobody's using it."
3. **What it is**, in one plain line plus one analogy: "a key-value store, basically a hash
   map in the cloud."
4. **Its job here**: "short code in, long URL out."

Then **bridge with the problem the new piece creates**: "we have a database. But who's
allowed to touch it?" That question *is* the next component. Every 2–3 components, drop a
`checkpoint` ("so far: …"). End with a **roll call**: each component lights up in turn
with its one-line job (`roll_call`).

Best for: "design X" videos, cloud architectures, pipelines.

---

## More techniques (from the transcripts)

### 13. "How would you build this yourself?"
Before naming the real tool, have the viewer design the obvious version: "without
Ingress, you'd run an nginx box and write routing rules by hand." Then reveal the real
thing as **that same idea, packaged**. The viewer already understands it because they
invented it a moment ago. 3b1b builds whole videos this way ("let's invent our own
currency"); KodeKloud uses it in a single beat.

### 14. Pause and predict
At the moment the pieces for an answer are all on screen, **ask the question and hold for
2–3 seconds** before answering: "two people get the same short code. What should
happen?" Use `self.predict()`. Use it **once or twice per video**, at the genuinely
satisfying moments, not at every step. Keep it short: a narrated video can't wait long.

### 15. Deflate the jargon
Define a scary term as the boring thing it really is, and say that's all it is: "a node is
just a computer in the cluster. That's it." / "'mining' really just means collecting
transactions, doing a lot of guessing, and announcing the result." Strip the mystique
first; add the nuance later.

### 16. Give permission to ignore a detail, then pay it off
Name a detail you're skipping so the viewer doesn't worry about it: "there's a small catch
with the first slot; ignore it for now." Then **come back to it** before the end. An
unflagged gap makes viewers think they missed something. A flagged one makes them trust
you. Also say when a detail isn't needed to *use* the thing, only to understand it.

### 17. Separate the look-alikes out loud
When two quantities or ideas are easy to confuse, **name both and contrast them on
screen**: "two different numbers here: how fast requests arrive, and how fast we can
process them." System-design pairs that need this: latency vs throughput, replica vs
shard, horizontal vs vertical, timeout vs retry, the controller vs the rules it reads
(Ingress controller vs Ingress resource), authentication vs authorization.

### 18. Split a concept into its two named halves
Many tools are "a thing that runs" plus "the config it reads". Name the split explicitly
and show which half the viewer writes: the Ingress **controller** (you deploy it once)
vs Ingress **resources** (you write many). Same for scheduler vs pod spec and load
balancer vs target group. Then add the gotcha that follows: "create rules without
a controller and nothing happens."

### 19. Small but not too small, then scale it up
Work the mechanism at a size you can draw (3 servers, 16 slots, 4 shards). Once it's
understood, **jump to the real numbers in one sentence** to show it holds: "with 256 slots
you still only need 8 checks." The small version teaches; the scale-up impresses.

### 20. One vivid number when size is the point
If the argument rests on something being huge or tiny, give **one** comparison the viewer
can feel, then move on: "a hash with 256 bits has more possible values than there are
atoms in the observable universe, so guessing is hopeless." One per video.

### 21. Say the goal before the mechanism
Before showing *how* a component works, say what you'd **hope** it could do: "ideally,
the load balancer would only send traffic to servers that are actually alive." Then
build the mechanism that delivers that hope (health checks). The mechanism then reads as
a solution, not a list of steps.

### 22. One default picture per concept
Pick one canonical image and promise to reuse it: "whenever I say *shard*, picture one of
these cabinets." Reuse the same icon, colour and position every time the term comes back,
across videos in a series. Then translate between the picture and the numbers
(cabinet ↔ `user_id % 4`) so both views stick.

### 23. Close with scope
End by saying what was covered and what was deliberately left out: "that's the core
idea. Real systems add X and Y, which we'll cover next." It gives the viewer a solid
trunk to hang later details on, and sets up the next video.

---

## Narration rules (for `self.say`)

- Talk to the viewer: **"you", "your app"**. Use present tense and active voice.
- Use **short sentences, one idea each**, 8–25 words per `say` block.
- Spell out numbers the way you'd say them when the rhythm matters ("about ten each").
- **Never** use a term in the takeaway or caption that the video didn't explain.
- Don't read the caption aloud. The caption is the *term* or the *rule*; the voice explains it.
- Prefer "So…", "But…", "Now…" as connectors. These are how a teacher speaks.
- End lines on the important word, because that's where the bookmark/animation lands.
- For a predict beat, the `say` block **ends on the question**; call `self.predict()`
  outside it, and start the next `say` with the answer ("Right: the second write is
  rejected…").
- Bridges between components are questions about the *new* gap: "We have a database. But
  who's allowed to touch it?"

---

## Mapping the explanation onto the animation

| Teaching move | Animation move |
|---|---|
| Hook symptom | Show the symptom happening (RED packet bounce, `fail`, a slow `send_packet`) *before* any fix appears |
| Name it | Draw the component **on the word** that names it (bookmark), and put the term in the caption |
| Trace one request | One `send_packet` hop by hop with a `mono()` label riding along; `pulse` the node doing the work |
| Fix | **Keep the same layout**; only the new component appears, so the change is the one thing that moves. Replay the *same* trace |
| Generalise | Only now use `stream` / `fan_out` for bulk traffic |
| Analogy | A brief `script()` caption ("think: phone book"), not a new drawing |
| Numbers | `mono()` counters / labels above nodes; change them as the narration does the arithmetic |
| Focus | `dim()` everything not being talked about. If the narration is about the cache, the DB dims |
| Trade-off / next problem | RED `flash_edge` or `fail` on the new weak point (e.g. the load balancer itself) |
| Recap | `wipe()` and then `quote()` with the one-line takeaway, or `pros_cons` |
| Component tour preview | `draw_all` the finished design, hold, then `dim()` everything and rebuild piece by piece |
| Threat ladder rung | the actor (named `Node("user", "Bob")` in RED) does the bad thing: `send_packet` in RED, then `fail` on the victim |
| Pile-up | keep every workaround **on screen**, getting busier; then `ReplacementTransform` the whole cluttered group into the one new component |
| Predict | `self.predict("question?")`: question with a filling timer ring, 2–3 s |
| Running summary | `self.checkpoint([...])` every 2–3 components; it grows in the top-left |
| Assembly recap | `self.roll_call([(node, "its one job"), ...])` |
| Look-alikes | two `mono()` labels or two counters side by side, in different colours, changing differently |
| Scale-up | `Transform` a small `mono()` number into the real one while the diagram stays put |

---

## Clarity check (do this before rendering)

Read the script as a beginner who has never heard the topic's name:

1. After the first 20 seconds, can they say **what problem** this solves?
2. Is every technical term **defined before or as** it's used? Circle each one.
3. Is there **one traced request** with named actors before any bulk traffic?
4. Is there at least one **concrete observation** that supports the **claim**?
5. Is the **cost** of the solution stated?
6. Does the recap use **only words the video taught**?
7. Does every animation **follow the narration**? Nothing should move before it's mentioned
   or after the voice has moved on.
8. Is every new component **triggered by a specific failure or need** the viewer just saw,
   by a named actor where possible? (No "next, let's add a cache.")
9. Is there **a pause-and-predict moment** at the most satisfying point, and does every
   "ignore this for now" get **paid off** before the end?
10. If two easily confused terms appear, are they **contrasted out loud**?

Revise weak lines and their matching shots together.

---

## Before → after (load balancing)

**Before (unclear):** "Imagine your app runs on a single server. As more users show up,
every request lands on that one machine. Eventually it hits its limit… The fix is a load
balancer… round robin… health checks… So: scale out, not up."
→ It never says what "its limit" looks like, never says what a load balancer *is*, defines
nothing, and the takeaway uses two terms that were never taught.

**After:** see `examples/load_balancer_narrated.py`. Hook with a symptom → trace Alan's
request → make the server bigger (vertical) and hit the ceiling → copies of the app
(horizontal) → "which copy answers?" → load balancer as *just a server that forwards*,
one public address → round robin with unequal work → health
check as "are you alive?" ping → cost: the load balancer can fail too → recap that names
scale up / scale out *after* both were shown.

---

## Teaching angles by topic

Hook · analogy · numbers to use · misconception · the "but…" that leads to the next topic.

| Topic | Hook question | Analogy | Concrete numbers | Misconception to kill | Next problem |
|---|---|---|---|---|---|
| Load balancing | "Ten copies of your app, so which one answers?" | receptionist directing visitors | 10 servers, 100 requests → ~10 each | "it's special hardware" (it's usually just software) | the LB is a single point of failure |
| Vertical vs horizontal | "CPU at 80%, feed is slow. Bigger box or more boxes?" | bigger truck vs more trucks | 2× price for 1.3× power at the top tiers | "just buy a bigger server forever" | many servers → which one answers? (LB) |
| Stateless vs stateful | "Users get logged out and you changed nothing" | a note in one waiter's pocket vs the shared order board | Alan: Server One → Server Five | "storing photos makes you stateful" (it doesn't) | sticky sessions hide it but return single-server failure |
| Caching | "Messi's post: the same row read a million times" | keeping your keys by the door, not in the basement | under 1 ms vs 20–30 ms | "cache everything" (cache small, hot, rarely-changing data) | stale data: a deleted photo still served |
| Read replicas | "Reads are drowning the database" | photocopies of a book for a library | 1 primary + 2 replicas = 3× reads | "replicas add storage" (they hold identical copies) | replication lag; failover |
| Sharding | "Fifty million users: the data no longer fits on one machine" | filing cabinets split A–H, I–P, Q–Z | `user_id % 4`; Alan 10 → shard 2 → shard 0 with 5 shards | "replicas solve size" (only sharding does) | hot shards; resharding moves everyone → consistent hashing |
| Message queues | "Upload a photo, then wait 8 s for thumbnails?" | an order ticket rail in a kitchen | handler returns in 50 ms; workers take 2 s each | "queues deliver exactly once" (usually at least once) | duplicates → idempotency |
| CDN | "Users in Sydney, server in Virginia" | a local warehouse vs shipping from the factory | 30 thumbnails × 200 ms round trip | "it's about bandwidth" (mostly round-trip latency) | cache invalidation at the edge |
| CAP | "The link between two databases just broke, and a write arrives" | two bank branches that can't phone each other | 1,000 vs 1,001 likes; $10 spent twice | "pick any two of three" (partitions aren't optional, so it's C vs A during one) | per-data choice: likes vs payments |
| Rate limiting | "One script sends 10,000 requests a second" | a bucket of tokens; each request spends one | 5 tokens, refill 1 per second | "it's only for attackers" (it also protects you from your own bugs) | where to store counters across servers |
| DNS / request path | "You type photoapp.com and press Enter. Then what?" | DNS = phone book, IP = phone number | 4 hops, each one a round trip | "HTTPS hides everything" (IPs and SNI are still visible) | latency → caching and CDNs |
| Kubernetes | "A container crashed at 3 a.m. Who restarts it?" | cargo ships (workers) and a control ship | 3 nodes, 1 fails → pods move | "Kubernetes runs containers" (the runtime does; k8s decides where) | how traffic finds moving pods (Services) |
| Microservices | "One bug in payments takes down the whole site" | one big kitchen vs food-court stalls | 1 deploy vs 12 independent deploys | "microservices are always better" (network calls, more to operate) | service-to-service calls fail → timeouts & retries |
| Timeouts / retries | "The payment service hangs. Does your app hang too?" | hanging up after it rings too long | 2 s timeout, 3 retries with backoff | "retry immediately and forever" (retry storms) | retries duplicate work → idempotency keys |
