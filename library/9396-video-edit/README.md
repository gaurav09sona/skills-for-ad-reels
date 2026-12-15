# claude-video-edit

A Claude Code skill that edits talking-head, tutorial, explainer and Short videos together with you: word-accurate cuts, motion graphics locked to your words, sound effects made from math, honest loudness, frame-exact 4K renders. It also turns a finished long video into vertical reels that open on a hook and tell the idea with animation.

![Claude can't hear sound: the waveform of the sentence being spoken, measured live](docs/images/hero.jpg)

> **This repo makes good edits possible. It does not make them for you.**
> The real power is still yours: your eye, your notes, your taste. Claude cuts, measures and builds fast. You watch, give notes and decide.

▶ **Video (Turkish):** [how Claude edits my videos, with a live edit using this repo](https://youtu.be/YsBLOjneHpU)

[Türkçe açıklama aşağıda](#türkçe).

## Quick start

**1. Install the tools once.** Python 3.10+, ffmpeg, Node 20+, Google Chrome, and one Whisper backend.

macOS (Apple Silicon, with [Homebrew](https://brew.sh)):

```bash
brew install python ffmpeg node numpy whisperkit-cli
```

Linux or Windows: install ffmpeg, Node 20+ and Chrome from their sites, then (in a virtual environment if your system asks for one):

```bash
python3 -m pip install numpy faster-whisper
```

It is built and tested on macOS. Linux and Windows use the same tools but are less tested.

**2. Install the skill.**

```bash
git clone https://github.com/YildizDikme/claude-video-edit ~/.claude/skills/video-edit
```

That is all. You do not paste anything into a prompt: Claude Code loads the skill by itself and uses it whenever you ask for a video edit. To update later: `git -C ~/.claude/skills/video-edit pull`.

**3. Edit a video.** Make a folder, put your raw clips in `src/`, and open Claude Code there:

```bash
mkdir my-video && cd my-video && mkdir src
# copy your clips into src/
claude
```

Then just say what you want, for example:

> Edit the clips in src into a 10-minute educational video. Cut retakes and pauses. Propose chapters. Calm graphics, no sound effects.

> This is a Short. Tight cuts, captions on, more energetic graphics.

> Make Instagram reels from https://youtu.be/… : as many as the video has ideas.

**4. The first time, Claude gets to know you.** It asks a few questions in one message (your name, your colours, your logo, your usual videos, sound effects or not) and remembers the answers for every later video. See [It remembers you](#it-remembers-you).

## Two different jobs

| | Long video (YouTube edit) | Reels / Shorts from a long video |
|---|---|---|
| You give | raw takes in `src/` | the finished long video (a link or the file), plus raw camera files if you have them |
| Claude does | cuts and joins the raw takes: retakes, false starts and breaks out, every cut on a word edge, in your script's order | pulls each idea out of the long video: your strongest line first, a giant hook title from the first frame, the idea told with animation |
| On screen | you, with cards that help | animations carry the reel; your face shows in a few beats |
| Workflow | [`SKILL.md`](SKILL.md) | [`shorts/SHORTS.md`](shorts/SHORTS.md) |

Claude decides which one you asked for first, and never mixes their rules.

## How a session goes

1. Claude transcribes the clips, makes a rough cut (retakes and pauses out, words never clipped) and gives you a preview link.
2. You watch and give notes with timestamps: "0:36 cut the pause after this word", "1:12 show an example here". One round at a time. Screenshots of what you mean help a lot.
3. Claude proposes chapters, then builds the graphics chapter by chapter, and you review each part.
4. Sound effects only if you want them.
5. When you approve the preview, Claude renders the final video (up to 4K) and gives you the length, the loudness and the YouTube chapter list.

Good edits come from these short review loops. Expect several rounds.

## What it can do

<table>
<tr>
<td width="50%"><img src="docs/images/math.jpg" alt="The video's own sound measured every 10 ms, with the formula on screen"><br>Explains with real data: the video's own sound, measured every 10 ms, the math on screen.</td>
<td width="50%"><img src="docs/images/rings.jpg" alt="A frame locked onto the score in a web app"><br>Frames that lock onto the part of the screen being talked about and follow the scroll.</td>
</tr>
<tr>
<td><img src="docs/images/data.jpg" alt="Drawn faces being scanned to explain what data means"><br>Abstract ideas drawn: what "the model needs a lot of data" actually means.</td>
<td><img src="docs/images/proof.jpg" alt="Real score cards from three runs"><br>Real results from the recording instead of invented examples.</td>
</tr>
<tr>
<td><img src="docs/images/mistakes.jpg" alt="A real mistake with the before and after"><br>Mistakes shown honestly: the real screenshot, the note, the fixed version.</td>
<td><img src="docs/images/profile.jpg" alt="Lower third with the creator's name"><br>Your name and colours from your profile, on every video.</td>
</tr>
</table>

Frames from my own videos edited with this skill (Turkish, with English on screen).

## It remembers you

On the first run Claude asks, in one message: your name and role for the lower third, your channel and languages, the colours you like and the ones you never want, your logo, your usual video types, and whether you want sound effects. The answers go to `~/.claude/video-edit/profile.md` (your logo to `~/.claude/video-edit/brand/`) and are used in every later video without asking again.

When you give a rule meant for all your videos ("no sound on transitions", "always deliver 4K"), Claude adds it to the profile and tells you. The profile stays on your computer; it is never part of a project or a repository. You can open and edit it any time.

## Shorts from a long video

![Six frames of one reel: the hook, a company told with its own animation, a real chart, a concept demo, where a bug is caught, the channel end card](docs/images/reel.jpg)

Give Claude a link to your long video (or the file) and ask for reels. It watches the whole video, transcribes it, finds every idea that stands on its own, and cuts one vertical reel per idea from your own sentences: a double hook (a giant title on screen from the first frame, and your strongest line moved to the start of the audio), the idea told with one word-synced animation per sentence (logos, counters, code, real charts, concept demos), your face as a medium shot that follows you, captions, sound effects, and an end card with your channel (avatar, subscribers, a Subscribe button that gets pressed). It downloads only the 4K ranges it needs, checks every cut by re-transcribing it, and watches the finished reel before handing it over, with an edit report and a posting plan.

> Make Instagram reels from https://youtu.be/… : as many as the video has ideas. Start each one with a hook, support it with animations.

Every reel follows the same formula, whatever the topic:

- **A double hook.** A giant title is readable on the first frame, and the audio opens on your strongest sentence, usually a question everyone shares. A news story or an example comes right after it as the proof, joined by your own bridge line.
- **One animation per sentence**, locked to the spoken word: logo strips that count 1/6 … 6/6, "moved from X to Y" chips, speed races, code that rewrites itself into another language, real charts wiped in, big counters, stamps, a small demo that explains a term to someone who never heard it. Real evidence beats invented examples, and nothing illustrative goes on screen without saying so.
- **Your face as a medium shot**, tracked so you stay centred (Apple Vision), shown in the hook, once in the middle and at the end. If the long video only has a camera bubble, Claude looks for your raw camera files and finds the right moments by sound.
- **An end card with your channel**: avatar, name, subscriber count counting up, a Subscribe button that gets pressed. The numbers come from your profile.

The workflow is in [`shorts/SHORTS.md`](shorts/SHORTS.md); the taste it applies (what was approved and rejected in real reviews) is in [`shorts/taste.md`](shorts/taste.md); complete reels are in [`shorts/examples/topic-reel`](shorts/examples/topic-reel) (the default formula) and [`shorts/examples/web-reel`](shorts/examples/web-reel) (a website reel). Sound effects come from Mixkit's free library and are downloaded to your machine by `shorts/tools/sfx_fetch.py` (the licence does not allow redistributing the files).

## Creative, with purpose

The skill tells Claude to explain, not decorate: draw the abstract idea, show a small "what is this" box for tools the viewer may not know, use the video's own measured data and your real screenshots, show mistakes with the real before and after, and vary the form instead of pasting the same card. Videos are split into chapters by meaning, with titles that say what the viewer gets.

Transitions are part of the template: a short chapter veil that closes before the cut, a text veil for inserts and montages, a blur dip where the picture jumps, a dark blur dip where a cut changes the subject, and a calm goodbye screen. They are silent by default.

## Why it works: Claude can't hear

Everything this skill knows about sound is measured: word timestamps from Whisper, a 10 ms energy envelope, loudness meters. So the workflow is built around that:

- **Cuts follow the measured energy, not guesses.** Each cut snaps to the real start and end of a word in the waveform.
- **Picture and sound share one clock.** Graphics and sound effects are triggered from the same timeline, so effects land on the picture without anyone listening for sync.
- **The voice is never processed by default.** No noise reduction, EQ or compression: one linear gain only. Those filters are the usual cause of muffled voices.
- **A human reviews every stage.** Your ear is the final check for clipped words and effect levels.

## Try it without footage

```bash
cd ~/.claude/skills/video-edit
python3 scripts/sfx.py lib --out template/sfx
python3 scripts/serve.py --project . --port 5600
```

Open http://127.0.0.1:5600/template/?demo and press Space.

## What is inside

```
SKILL.md              the workflow Claude follows
reference/audio.md    cutting rules, loudness, sound effects, captions (the most important file)
reference/style.md    glass cards, neutral palette, typography, motion, transitions, things to avoid
reference/profile.md  the creator profile Claude writes on the first run and reads every time
reference/edl.md      the edit-list format
scripts/              transcribe, cuts, build, verify, loudness, sfx, mix (Python) · render, audit (Node)
template/             a scene page: engine, glass-card styles, chapter veils, transitions, demo beats
shorts/SHORTS.md      reels from a long video: ideas, hooks, cuts, layout, checks, delivery
shorts/taste.md       the reel taste learned from real reviews (approved / rejected)
shorts/engine/        1080×1920 reel engine: word clock, frame layers, captions, motion kit, web-panel layout
shorts/tools/         fetch (YouTube ranges), clipcheck, bubtrack + facetrack (camera circle), facecard + faces.swift (face card tracking), camalign (find pieces in raw camera files), prep, joins, sheet, sitecap, render, mix, sfx_fetch
shorts/examples/      complete reels: topic-reel (hook + animation formula), web-reel (website reel)
docs/images/          the pictures in this README
```

## Video types

| Type | Graphics | Effects | Cuts |
|---|---|---|---|
| Educational / explainer | calm, clear diagrams, slow camera, three.js only when it explains | none, or only where a sound is the subject | natural |
| Talk | few long-lasting cards, never over the face | none by default | natural or tight |
| Tutorial | zoom into the screen, highlight frames, steps | optional soft clicks | natural |
| Short (from raw takes) | bigger, faster, hook in 2 s, captions | allowed, under the voice | tight |
| Reel from a long video | giant hook title from frame 0, one animation per sentence, medium-shot face card (see `shorts/`) | yes, under the voice | on measured silence |

## Limits

- Claude can't judge taste, emotion, or whether a mix "sounds good". Listen to every flagged join and every effect level.
- Whisper makes mistakes with names and technical words. Check the transcript.
- It is made for talking-head, tutorial, screen-recording and Short videos. Colour grading, multi-camera edits and music videos are not covered.
- Long videos take time and tokens. On a smaller plan, work chapter by chapter.
- Rendering through a browser is slow, about 10 fps per worker at 1080p. Use several workers for long videos.
- Face tracking for reels uses Apple Vision (macOS). Elsewhere, set the face card's position by hand.

## License

MIT. See `LICENSE`.

---

## Türkçe

Konuşma, eğitim, ekran kaydı ve Short videolarını sizinle birlikte editleyen bir Claude Code skill'i: kelime sınırından kesim, sözlerinize kilitli animasyonlar, matematikten üretilen ses efektleri, doğru ses seviyesi ve kare kare 4K render. Bitmiş bir uzun videodan da hook ile açılan, fikri animasyonla anlatan dikey Reels'ler çıkarır.

> **Bu repo iyi edit yapmayı mümkün kılıyor, sizin yerinize yapmıyor.**
> Asıl güç hâlâ sizde: gözünüz, notlarınız, zevkiniz. Claude hızlı keser, ölçer ve kurar; siz izler, not verir ve karar verirsiniz.

### Hızlı başlangıç

**1. Araçları bir kez kurun.** Python 3.10+, ffmpeg, Node 20+, Google Chrome ve bir Whisper.

macOS (Apple Silicon, [Homebrew](https://brew.sh) ile):

```bash
brew install python ffmpeg node numpy whisperkit-cli
```

Linux ya da Windows: ffmpeg, Node 20+ ve Chrome'u kendi sitelerinden kurun, sonra (sisteminiz isterse bir sanal ortam içinde):

```bash
python3 -m pip install numpy faster-whisper
```

macOS'ta geliştirildi ve test edildi. Linux ve Windows aynı araçları kullanır ama daha az denendi.

**2. Skill'i kurun.**

```bash
git clone https://github.com/YildizDikme/claude-video-edit ~/.claude/skills/video-edit
```

Bu kadar. Hiçbir şeyi prompta yapıştırmanız gerekmez: Claude Code skill'i kendisi yükler ve video editlemek istediğiniz her seferde kullanır. Güncellemek için: `git -C ~/.claude/skills/video-edit pull`.

**3. Video editleyin.** Bir klasör açın, ham kliplerinizi `src/` içine koyun ve Claude Code'u orada açın:

```bash
mkdir videom && cd videom && mkdir src
# kliplerinizi src/ içine kopyalayın
claude
```

Sonra ne istediğinizi söyleyin. Örneğin: "src içindeki klipleri 10 dakikalık bir eğitim videosuna çevir. Tekrarları ve duraksamaları kes, bölüm öner, animasyonlar sakin olsun, efekt koyma." Ya da: "https://youtu.be/… videomdan çıkarabildiğin kadar Reels çıkar, hepsi hook ile başlasın, animasyonlarla destekle."

**4. İlk seferde Claude sizi tanır.** Tek mesajda birkaç soru sorar (adınız, renkleriniz, logonuz, genelde çektiğiniz videolar, ses efekti isteyip istemediğiniz) ve cevapları sonraki bütün videolar için hatırlar.

### İki ayrı iş

- **Uzun video (YouTube editi):** Ham çekimleri `src/` içine koyarsınız. Claude tekrarları, yarım cümleleri ve araları çıkarıp çekimleri kelime sınırından keserek senaryo sırasıyla birleştirir. Ekranda siz varsınız, kartlar yardımcıdır.
- **Uzun videodan Reels/Shorts:** Bitmiş uzun videoyu (link ya da dosya) verirsiniz. Claude her fikri ayrı bir dikey videoya çevirir: en güçlü cümleniz başa alınır, ilk karede ekranın üstünde dev bir hook yazısı olur, fikir animasyonlarla anlatılır, yüzünüz birkaç anda görünür.

Claude önce hangisini istediğinizi ayırır, iki işin kurallarını birbirine karıştırmaz.

### Bir çalışma nasıl ilerler

1. Claude klipleri yazıya döker, kaba kurguyu yapar (tekrarlar ve duraksamalar çıkar, kelimeler kırpılmaz) ve size bir önizleme linki verir.
2. Siz izler ve zamanla not verirsiniz: "0:36'da bu kelimeden sonraki boşluğu kes", "1:12'de buraya örnek koy". Her seferinde bir tur. Ne demek istediğinizi gösteren ekran görüntüleri çok işe yarar.
3. Claude bölümleri önerir, sonra animasyonları bölüm bölüm kurar; her parçayı siz kontrol edersiniz.
4. Ses efektleri sadece isterseniz.
5. Önizlemeyi onayladığınızda Claude final videoyu (4K'ya kadar) render alır; süreyi, ses seviyesini ve YouTube bölüm listesini verir.

İyi edit bu kısa kontrol turlarından çıkar. Birkaç tur bekleyin.

### Sizi hatırlar

İlk kullanımda Claude tek mesajda sorar: alt bant (lower third) için adınız ve unvanınız, kanalınız ve dilleriniz, sevdiğiniz ve hiç istemediğiniz renkler, logonuz, genelde çektiğiniz video türleri ve ses efekti isteyip istemediğiniz. Cevaplar `~/.claude/video-edit/profile.md` dosyasına (logo `~/.claude/video-edit/brand/` klasörüne) kaydedilir ve sonraki her videoda tekrar sorulmadan kullanılır.

Tüm videolarınız için bir kural verdiğinizde ("geçişlerde ses olmasın", "her zaman 4K ver") Claude bunu profile ekler ve size söyler. Profil sizin bilgisayarınızda kalır, hiçbir projeye ya da repoya girmez. İstediğiniz zaman açıp düzenleyebilirsiniz.

### Yaratıcı ama amaçlı

Skill, Claude'a süslemeyi değil anlatmayı söyler: soyut fikri çizer, izleyicinin bilmeyebileceği araçlar için küçük bir "bu nedir" kutusu gösterir, videonun kendi ölçülmüş verisini ve sizin gerçek ekran görüntülerinizi kullanır, hataları gerçek önce/sonra haliyle gösterir. Video anlamına göre bölümlere ayrılır, başlıklar izleyicinin ne öğreneceğini söyler. Yukarıdaki görseller bu skill ile editlenmiş kendi videolarımdan.

Geçişler şablonun içinde: kesimden önce kapanan kısa bölüm perdesi, araya giren videolar ve kesitler için yazılı perde, görüntünün sıçradığı yerde bulanık geçiş, konunun değiştiği kesimde kararan bulanık geçiş ve sakin bir veda ekranı. Varsayılan olarak geçişlerde ses yoktur.

### Neden işe yarıyor: Claude duymaz

Bu skill sesle ilgili her şeyi ölçerek yapar: Whisper kelime zamanları, 10 ms'lik enerji zarfı ve ses yüksekliği ölçümleri. Bu yüzden:

- **Kesimler ölçülen enerjiye göre yapılır.** Kelime başları ve sonları dalga formundaki gerçek yerinden kesilir.
- **Görüntü ve ses aynı saatten tetiklenir.** Animasyon da efekt de aynı zaman çizelgesinden çalıştığı için efekt görüntüye oturur.
- **Ses varsayılan olarak işlenmez.** Gürültü azaltma, EQ ya da kompresör yok, sadece doğrusal kazanç var. Boğuk sesin en sık sebebi bu filtreler.
- **Her aşamayı bir insan kontrol eder.** Kırpılmış kelimede ve efekt seviyesinde son karar sizin kulağınız.

### Uzun videodan Short'lar

Claude'a uzun videonuzun linkini (ya da dosyasını) verip Reels isteyin. Videoyu baştan sona izler, yazıya döker, kendi başına anlatılabilecek her fikri bulur ve her fikir için sizin cümlelerinizden bir dikey video kurgular. Konu ne olursa olsun formül aynıdır:

- **Çift hook:** İlk karede ekranın üstünde dev bir başlık okunur, ses de en güçlü cümlenizle açılır (genelde herkesi ilgilendiren bir soru). Haber ya da örnek, sizin kendi köprü cümlenizle hemen ardından kanıt olarak gelir.
- **Her cümleye bir animasyon,** söylenen kelimeye kilitli: 1/6 … 6/6 sayan logo şeridi, "X'ten Y'ye geçti" çipleri, hız yarışı, başka dile dönüşen kod, açılan gerçek grafikler, büyük sayaçlar, damgalar, bir terimi hiç duymamış birine anlatan küçük örnekler. Uydurma sayı yoktur, temsili olan ekranda belirtilir.
- **Yüzünüz orta planda,** Apple Vision ile takip edilip ortalanır. Hook'ta, ortada bir kez ve sonda görünür. Uzun videoda sadece kamera balonu varsa Claude ham kamera kayıtlarınızı arar ve doğru anı sesten bulur.
- **Kanal kartıyla kapanış:** profil fotoğrafınız, adınız, sayarak gelen abone sayınız ve basılan bir Abone ol düğmesi. Sayılar profilinizden gelir.

Yalnızca gereken 4K aralıkları indirir, her kesimi ölçerek kontrol eder ve teslim etmeden önce videoyu baştan sona izler; kurgu raporu, paylaşım planı ve paylaşım sırasına dizilmiş dosyalarla birlikte verir.

İş akışı [`shorts/SHORTS.md`](shorts/SHORTS.md), uyguladığı zevk (gerçek incelemelerde onaylanan ve reddedilenler) [`shorts/taste.md`](shorts/taste.md), tam bir örnek [`shorts/examples/topic-reel`](shorts/examples/topic-reel) içinde. Ses efektleri Mixkit'in ücretsiz kütüphanesinden `shorts/tools/sfx_fetch.py` ile sizin bilgisayarınıza indirilir (lisans dosyaların dağıtılmasına izin vermiyor).

### Sınırlar

- Claude zevki, duyguyu ya da bir sesin "güzel olup olmadığını" yargılayamaz. İşaretlenen her birleşimi ve her efekt seviyesini dinleyin.
- Whisper isimlerde ve teknik kelimelerde hata yapar. Dökümü kontrol edin.
- Konuşma, eğitim, ekran kaydı ve Short videoları için yapıldı. Renk düzeltme, çok kameralı kurgu ve müzik videoları kapsamında değil.
- Uzun videolar zaman ve token ister. Küçük bir pakette bölüm bölüm çalışın.
- Reels'teki yüz takibi Apple Vision kullanır (macOS). Diğer sistemlerde yüz kartının yerini elle verin.

Lisans: MIT.
