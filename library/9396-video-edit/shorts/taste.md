# House style for reels (from the creator's reviews)

What the creator of this repository approved and rejected while we cut her Instagram reels, with her words where they matter. Apply all of it without being asked again. When she gives a new note, add it here (or to her profile if it is personal) with the date.

## What she likes in other reels

Saved references (Instagram, 2026): the first second always puts **a person and the subject together** with a short line of text: a title card above a talking head, a website floating as a 16:9 card over a blurred copy of itself, a news screenshot with one number circled, a painting behind the speaker with the headline under it. Captions are 1–3 words, centred, often one word in a different face (serif italic or colour). Website showcases let the site's own transitions be the edit (an image grows from the page to fill the frame). Transitions are pushes and whips with motion blur; cards and paper strips fly in. Faces are medium shots.

## Approved

- **Premium and calm**: flat near-black ground with a faint dot grid, white type, one accent. Geist (800 for captions, 900 for titles), Geist Mono for small labels, one display serif for emphasis.
- **A reel borrows its subject's design.** For a website reel the accent and the serif come from the site (Gilded Bough: gold + EB Garamond italic; ring motifs). This is what keeps reels from looking like a template.
- **Face first, about half the time** ("insanlar gerçek kişi görünce daha hızlı bağlanıyor"), never the whole reel.
- **Web-project reels: the site on top, the face below** ("yukarıda web site olsun aşağıda ben olayım"), the site horizontal and whole, from the first frame.
- **When her camera is not in the source, the site moves to the middle and comes back up** when she returns.
- **Sound effects** under the voice, from free-licence libraries (Mixkit): swoosh, whip, click, pop, sparkle, typing kept quiet ("sesler efsane olmuş").
- **The end card** ("Devamı YouTube kanalımda", channel row, link in the description) arrives the instant the last word ends.
- **Several reels per long video**, each one idea ("tek short çıkart demedim, çıkartabildiğin kadar çıkar").
- **Captions under the face**, never over it ("yazı üstüme gelmiş").
- **Dark covers** in her YouTube thumbnail style, her cut-out in front, nothing over her face ("yüzüm önde durmalı").
- **The real thing**: real recordings, real numbers (the long video's real view count, climbing and landing on the exact number), honest labels on comparisons.

- **Show what the repo does, with her own work.** A reel about her tool shows real cards from her published videos
  (the 100K ones, labelled with the video and its views), the raw takes it cuts, the before/after numbers. Not only the
  tool's name. "Ham videoları bildiğin kestiriyorum, kendi tasarımlarımı örnek göster."
- **Her voice clone (Fish Audio) is allowed** for an extra reel or a missing line, always disclosed on screen and in the
  voice ("bu videodaki ses de benim sesim, Fish Audio ile ürettim"). No talking face over a generated voice: her photo
  with a level ring instead.
- **Every reel opens with her face fixed in place** (no slide-in, no iris) and "Name / Developer · YouTuber" under it.

- **(2026-11-25, round 5) Full-screen sweeps over every cut** ("büyük ekran geçiş ekranı yap, kesintiler görünmez"):
  a dark slab crosses the whole frame and the cut happens under it; chapter joins carry a big title. Captions run on
  above it.
- **A screen recording with her camera on one side: show the other side, closer** ("sağ tarafı alma, solu al, repo da
  yakın durur"). This is not the website rule below: her own sites stay whole; a GitHub page or a tool screen inside the
  long video is cropped to the part being talked about.
- **Proof with motion** ("yıldız sayısını tam ortaya getir, kanıtlı olsun"): the page's real element (GitHub's
  "Star 3.5k" button) lifts off the page, flies to the centre and a counter lands on the number, with the repo path
  under it. "Çok yaratıcı ol": find one moment like this per reel.

- **(2026-11-26) The reel formula: a double hook and animations that carry the idea** ("çok iyi olmuş ya bayıldım …
  viral olacak reelslar yapmamız lazım"). A giant hook title on the top of the frame from frame 0 *and* her strongest
  sentence first in the audio ("hepsine hooklarla başla, yazı olarak ve benim konuşmamda da"). Then the topic told with
  dense, word-synced animations: language and company logos, counters, code, charts ("bu short ne kadar animasyon
  olursa o kadar iyi … herkese hitap etmeli"). Details in SHORTS.md, "The reel formula".
- **(2026-11-26) Open on the question, prove with the news** ("direkt sorudan başlatıyoruz ya, ondan sevdim"): a question
  everyone shares first, the news story right after it as the proof, joined by her own bridge line.
- **(2026-11-26) A medium-shot face card that follows her face**, shown big in the hook, once in the middle and at the
  close ("ilk saniyeler gözüküyorum, arada beni böyle göster, ama önemli olan çok dinamik animasyonlarla desteklemen").
- **(2026-11-26) The channel card at the end of every reel**: her YouTube avatar, subscriber count and video count
  ("youtube görüntümü en sona koyabilirsin, abone sayımı da koy").
- **(2026-11-26) Batches delivered in posting order**, one folder, the day in the file name ("yeni dosyaya taşı …
  sıraladığın gibi").

## Rejected (never again)

- Face too close or zoomed ("dibine girmişim", "gözümün içine mi sokmak istiyorsun"), punch-in zooms, freeze frames ("beni neden durdurdun, film mi çekiyoruz").
- Zooming into or cropping the website ("neden web siteyi sağdan soldan kırptın", "web sitelere inanılmaz zoomlamışsın").
- Cutting from all over the video into half sentences ("alakasız yerlerde kesmişsin, konuyu bağlamamışsın").
- Showing a product close-up in the face circle when her camera is missing ("burada neden benim görüntüm yerine şişeleri koyuyorsun").
- Hard cuts with no transition, gradients ("gradientli nefret ederim"), dark vignettes, glows, "AI slop", the same card pasted everywhere.
- A sentence cut before it ends, a dead stare before the end card, a leftover syllable at a join ("deeh diye kalıyor").
- Every sentence exploding into text, reasonless zooms, a template feeling.
- Information high on the frame or low in it (2026-11-25: "en yukarı yapmış, nasıl görecekler"): Reels/TikTok/Shorts UI
  covers ~250 px at the top and ~430 px at the bottom. Keep titles, cards, captions between y 260 and 1480.
- Sentences cut before they land (2026-11-25: "cümleyi sonlandıramadan kesiliyor"): leave the recording's own pause
  (`air: [0.1, 0.3]`) at every join, and test the last syllable of each segment by re-transcribing it.
- A hook reel that stops at the hook. Once the hook lands, go straight to what people asked for (the repos), then show it.
- (2026-11-25, round 4) A busy screen: a header line + step boxes + a meter ring + cards at once ("ekran çok kalabalık,
  nereye bakacağımızı şaşırıyoruz"); text pinned to the top; a small face (380 px: "benim görüntüm neden bu kadar
  küçük"); captions touching the face ("altyazı bana yapışmış"); the "ölçüyor" level-meter ring ("ne alaka"). Use the
  calm layout in SHORTS.md.
- Spending 20 s on a side topic (colours) in a reel whose point is something else. Keep the reel on its most valuable
  claim (for claude-video-edit: it cuts raw takes, transcribes and lists every repeat) and explain the other repo in
  one concrete sentence (Earshot: "7 tanıtım filmiyle kıyaslayarak düzenliyor").
- Old news presented as new (leave out "X just came out" in an older video), claiming an award her site did not win (the reference site won it; she built hers inspired by it).
- (2026-11-25, round 5) **Blurring her face**, even a 0.3 s dip at a cut ("görüntümü blurlaştırmışsın, iğrenç duruyor";
  "son kez diyorum"), and a dark disc over the long video's camera that darkens her. Face jumps left in view at the long
  video's own cuts ("görüntüm git gel yapıyor"). An ending clipped by a few hundredths ("repoya derken inanılmaz hızlı
  kesiliyor"). A side detour inside the main story (Premiere / subscriptions inside the repo story). A card that
  repeats what the long video's own card already shows.
- (2026-11-25, round 6) **A full-screen transition at every cut** ("saniye başı geçiş efekti var, böyle kullanmak zorunda
  mısın?"). Sweeps are for at most a chapter change, never as a cut-hider. The approved answer: her face for the hook
  (a light dip of the circle at a cut there is fine), then she is a voice while the reel shows the repos and the work
  as real pages + word-synced animations ("beni kaldır, sadece ses olur … iyi animasyonlar yap ama repoları göster");
  bring the face back only for a closing line that has no cuts.
- (2026-11-26) **A face crop that is too tight or stuck to one side, and a small circle**: "bazı yerlerde sağa
  yapışmışım, ayrıca bana çok yakın duruyor … ilk kısımlarda da küçük duruyorum". A reel that is not informative
  enough ("daha bilgilendirici olmalı").
- (2026-11-26) **An opener that points at something the viewer has not seen** is a risk: on "bu şirketler…" she first
  said "anlamsız oluyor böyle, şirketler neye geçiyor", then kept it ("böyle iyi olmuş") because the six logos land on
  screen as the word is said. Make frame 0 answer the pointer, or cut it.
