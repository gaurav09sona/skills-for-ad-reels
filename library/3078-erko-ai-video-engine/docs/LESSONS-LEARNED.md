# Lessons Learned — never repeat these

This file came out of frames the creator marked up during review. Read it before drawing a new video. Repeating one of these mistakes is not allowed.

## 1b. Titles never touch the board frame
- Text starts below the whiteboard's metal frame. It never sticks to the top edge, and letters are never half-cut.
- The title is centered inside the board; it is not right-aligned.
- `Ö` and `Ş` must be fully visible. Read the rendered frame; if a letter is cut off, do not ship it.

## 1c. Scene transitions are page turns
- No hard cuts between scenes. A short, soft slide.
- The transition sound is not a pop or noise — it is paper friction, a page turning.

## 1. Bold titles — never thin handwriting
- Whiteboard headings (like `GÖZÜN YALAN`) are NOT written in Kalam at 34px. At that size Kalam reads thin and weak.
- Headings use **Montserrat Black, at least 44px**. Kalam is only for notes and bullets.
- The highlighter band is wider than the text, the text is centered inside the band, and it never touches the band's edges.
- Dotted letters never drop out. The `Ö` in `GÖZÜN` stays visible. After rendering, read the heading from a still frame; if a letter is missing, do not ship it.

## 2. Every on-screen word is proper Turkish
- Banned (ASCII-stripped forms): `SERIT, KLIP, KAYMA, agiz, gec, golge, goz, olc, farki, guzel, yalani`.
- Cards, whiteboards, terminals, stamps: `ş ğ ü ö ç ı İ` must render fully.
- If the subtitles are correct, the board will be correct. Do not write the two in different "languages".

## 3. The character never climbs onto the desk
- In the studio the feet sit at `footY = 942`, scale `0.85`. Feet inside the contact shadow, on the floor.
- Coffee mug, monitor, keyboard never end up behind the character's body. If there is an overlap, change the pose.

## 4. Stamps and text graphics never cover what they annotate
- The stamp is not pressed over the peak moment that must stay readable. It goes to an empty corner.
- The character never sits on the last digit of a ruler. Every digit stays visible.

## 5. The board fills in sync with the spoken sentence
- While the voice is saying something, the board is never empty.
- A bullet appears on the second it is spoken. Nothing is written ten seconds late.

## 6. The cursor sits on the button being mentioned
- While "turn on the bell" is being said, the cursor is **on** the bell button, not below it.
- The subscribe click finishes on the subscribe sentence. The cursor is not still on subscribe during the bell sentence.

## 7. The subtitle file is the source of truth
- No guessed text, no old script, no lines from another video.
- Subtitles come from transcribing that exact voice file and enter at the second the sentence is heard.

---

<details>
<summary>Türkçe orijinal — HATALAR (bir daha yapılmayacak)</summary>

Bu dosya, kullanıcının işaretlediği karelerden çıktı. Yeni video çizerken burayı oku. Aynı hatayı ikinci kez yapmak yasak.

## 1b. Başlık tahtanın çerçevesine değmez
- Yazı tahtanın metal çerçevesinin altında başlar. Üst kenara yapışmaz, harf yarım kesilmez.
- Başlık tahtanın içinde ortalanır. Sağa yaslanmış durmaz.
- `Ö` ve `Ş` tam görünür. Kareden oku; yarım harf varsa basma.

## 1c. Sahne geçişi sayfa çevirme
- Sahne değişiminde sert kesme yok. Kısa, yumuşak bir kaydırma.
- Geçiş sesi pop ya da gürültü değil. Kâğıt sürtünmesi, sayfa çevirme.

## 1. Başlık kalın olur, ince el yazısı olmaz
- Tahta başlığı (`GÖZÜN YALAN` gibi) Kalam 34px ile yazılmaz. O puntoda Kalam ince durur, kalın görünmez.
- Başlık **Montserrat Black**, en az 44px. Kalam sadece not ve madde için.
- Fosforlu bant yazıdan geniş olur, yazı bandın içinde ortalanır, bandın kenarına yapışmaz.
- Noktalı harf düşmez. `GÖZÜN` içindeki `Ö` görünür. Render sonrası başlığı kareden oku; harf eksikse basma.

## 2. Ekrandaki her yazı düzgün Türkçedir
- `SERIT, KLIP, KAYMA, agiz, gec, golge, goz, olc, farki, guzel, yalani` yasak.
- Kart, tahta, terminal, mühür: `ş ğ ü ö ç ı İ` tam basılır.
- Altyazı doğruysa tahta da doğru olur. İkisini ayrı dilde yazma.

## 3. Karakter masanın üstüne binmez
- Stüdyoda ayak `footY = 942`, ölçek `0.85`. Ayak gölgenin içinde, zeminde.
- Kahve kupası, monitör, klavye karakterin gövdesinin arkasında kalmaz. Temas varsa poz değişir.

## 4. Mühür ve yazı grafiği kapatmaz
- Damga, okunması gereken tepe noktasının üstüne basılmaz. Boş köşeye gider.
- Karakter, cetvelin son rakamının üstüne binmez. Rakam görünür.

## 5. Tahta, söylenen cümleyle aynı anda dolar
- Ses bir şey söylerken tahta boş kalmaz.
- Madde, o maddenin söylendiği saniyede belirir. On saniye geç yazılmaz.

## 6. İmleç, söylenen butonun üstündedir
- "Zili aç" denirken imleç zil butonunun **üstünde** durur, altında değil.
- Abone tıklaması abone cümlesinde biter. Zil cümlesinde imleç hâlâ abonede olmaz.

## 7. Altyazı dosyanın kendisidir
- Metin tahmini, eski senaryo veya başka videonun cümlesi yazılmaz.
- Altyazı, o ses dosyasının çözümünden gelir ve cümlenin duyulduğu saniyede girer.

</details>
