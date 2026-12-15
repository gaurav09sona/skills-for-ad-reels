---
name: "video-skill-havuzu"
description: "Ömer'in tüm video üretim skillerini, stillerini ve aday GitHub araçlarını tek havuzda listeler; seçtirir, karşılaştırır. 'video havuzu', 'hangi skill', 'karşılaştır', 'video aracı' dendiğinde."
---

# Video Skill Havuzu

Etkileşimli sayfa (seç, karşılaştır, komut kopyala): https://claude.ai/artifact/PgHfvsoFvicwwdh77RcD6n
Sayfa kaynağı bu skill ile aynı veriyi taşır; havuza ekleme yapılınca **ikisi birlikte** güncellenir.

## Nasıl çalışır
1. Ömer "video yapalım / hangi skill / havuz" derse: önce kanal ve amacı sor (tek soru), sonra aşağıdan **en uygun 3 seçeneği** karşılaştırma tablosuyla göster (Maliyet · Zorluk · Süre · Gerekenler · Uygun kanal). Seçimi o yapar.
2. "Video içerik hazırla" denirse genel kural geçerli: önce VIDEO_FORMATLARI kataloğu gösterilir.
3. Seçilen bir **skill** ise o skill yüklenip uygulanır.
4. Seçilen bir **aday araç** ise doğrudan kurulmaz:
   - TikTok videosunun açıklamasından GitHub repo adını bul.
   - Sunucuda `tampon/` klasörüne `git clone --depth 1`; yalnız oku (SKILL.md, README, LICENSE, betikler).
   - Kontrol: MIT (ya da açık) lisans, yüksek yıldız, gizli istem/veri sızdırma yok, dışarı veri gönderen kod yok. Yıldız sayısı bu oturumdan okunamıyorsa bunu açıkça söyle.
   - GPU isteyen araçlar sunucuda çalışmaz → AKSARAY 1 GPU makinesi gerekir; Ömer onaylamadan kurma.
   - Uygunsa önce tamponda dene, sonra sisteme al; sonucu bu dosyada "Durum" olarak işaretle.
5. Bilgisayarına hiçbir şey kurulmaz; her şey sunucuda.

## A) Hazır skillerimiz
| Skill | Ne için | Maliyet |
|---|---|---|
| kanal-uretim-hatti | Kanal kartından yayına tam hat | Düşük kredi |
| gundem-tarih-video | Gündem + tarih hayat hikâyesi (KARMA format) | Düşük kredi |
| gercek-goruntulu-belgesel | Gerçek drone/stok görüntülü belgesel | Düşük kredi |
| antik-studyo-icerik | Konu, kancalı senaryo, haftalık plan, söz kartı | Ücretsiz |
| tarih-dm-icerik | Sabit kadro tarih mizahı | Kredi |
| kodla-film-stilleri | 22 kodla film stili (22: Fourier Harita) + "Tek Komut" 3D dünya | Ücretsiz |
| yagliboya-ai-kisa-video | Canlanan yağlıboya tablo | GPU/kredi |
| aksam | Karanlık doğa / ambient loop | GPU/kredi |
| ai-kisa-video-fikir-kutusu | 12 kısa video yapısı (Y1–Y12) | Ücretsiz (fikir) |
| teardown-simulator | Parçalarına ayrılan 3D makine | Ücretsiz (video için GPU) |
| bina-3d-simulator | Plandan 3D bina | Ücretsiz |
| video-dna-cikar | Beğenilen videonun DNA'sı | Ücretsiz |
| gorsel-video-istem | prompts.chat'ten istem seçme | Ücretsiz |
| youtube-ajan | Kanca puanı, başlık, SEO, analiz | Ücretsiz |
| karakter-video-promptu | Karakter kartı + referans görsel + bölümlü video istemi (Character Builder); seri karakterde yüz/kıyafet kaymasın | Ücretsiz (üretim kredisi ayrı) |
| fotoya-2d-karikatur-ekleme | Gerçek fotoğrafa özgün 2D çizgi karakter, gerçek dünyaya dokunur | Kredi |
| siluet-stili-video | Silüet çöp adam "Ya … olsaydı?" filmi (16:9, kodla; dar bant + soğuk renk imzası, 4 adımlı hook). Kaynak kodlaciz/siluet-stili (MIT), tamponda deneme bekliyor | Ücretsiz |
| MoneyPrinterTurbo (sunucu aracı, aşağıda A2) | Haber/bilgi Shorts: metin → ses → stok görüntü → altyazı | Ücretsiz |

## A1) Kodla üretilen seriler (kalıp aesun `icerik/`)
| Seri | Kanal | Kalıp | Durum |
|---|---|---|---|
| Fourier Harita — "Bu hangi ülke/il?" | Kozmos Lab TR | Natural Earth sınırı + DFT çemberleri (kodla-film-stilleri 22) | Türkiye pilotu hazır, onay bekliyor |
| Bu Matematik Hayatında Nerede? | Kozmos Lab TR | `icerik/kozmos_mp3/` (sahne.html + muzik.py + kayit.py); ses `sunucu/ses_kuyruk` (benim2), kelime zamanı `ses_hizala` | B1 MP3, B2 Shazam hazır, onay bekliyor; sıradaki: gürültü önleyici kulaklık, JPEG, MR, Wi-Fi/5G, deprem, ötegezegen, GES harmonikleri, ses tanıma |

## A2) Sunucuda kurulu araçlar
### MoneyPrinterTurbo — ✔ kuruldu (15 Kas 2026, harry0703/MoneyPrinterTurbo v1.3.10, MIT)
- Yer: tampon bölge `/opt/tampon/mpt`, kapsayıcı `tampon-mpt`, yalnız sunucu içinden `127.0.0.1:8180` (3 GB bellek, 2 çekirdek sınırı). Kurulum/güncelleme: aesun `sunucu/islem_tampon_mpt.sh` (sürüm satırını değiştir, `sunucu_islem` işini `tampon_mpt` ile tetikle; ön yedek otomatik).
- Ücretsiz zincir: elle doğrulanmış metin → Edge TTS (`tr-TR-AhmetNeural-Male`) → Pixabay stok klipler → otomatik altyazı (`BeVietnamPro-Bold`, Türkçe harfler tam) → 9:16 video. Müzik kapalı (telif). Anahtarlar (Pixabay, Gemini) Kasa'dan config.toml'a yazılı.
- **Güncel konuda metni Gemini'ye yazdırma:** bilgiyi web'den doğrula, metni kendin yaz, kısa cümleler (4–10 kelime, her biri noktayla biter). Görüntü arama terimlerini (İngilizce, ~10 adet, metin sırasıyla) de kendin ver.
- Yeni video: `sunucu/islem_mpt_cop31.sh` dosyasını `islem_mpt_<konu>.sh` olarak kopyala, yalnız `metin` ve `terim` listesini değiştir, push et, `inputs[islem]=mpt_<konu>` ile tetikle (~5–8 dk). Çıktı sunucuda `/opt/aesun/motor/cikti/`; kalite kapısı sonucu iş günlüğünde.
- Videoyu alma: iş çıktısı (artifact) indirmesi bu oturumdan engelli. `islem_mpt_cop31_bak.sh` kalıbıyla 720p'yi base64 olarak günlüğe bas, `gh api repos/ekinciomer-ai/aesun/actions/jobs/<job>/logs` ile ham günlüğü çek, VIDEO_BASLA–VIDEO_BITIS arasını çöz (`gh run view --log` uzun satırı keser).
- Bilinen zayıflık: stok görüntü konuya genel oturur, renkler soluk (doygunluk ~15), arada karanlık kısa klip çıkabilir. İyileştirme: klipleri elle seç, ffmpeg ile renk canlandır, telifsiz hafif müzik ekle.
- Örnek: COP31 Antalya, 48 sn — aesun `docs/ornek/moneyprinter/COP31_Antalya_deneme.mp4`. Ömer beğendi.
- Uygun kanal: Antik Stüdyo (gündem/biliyor musunuz), Kozmos Lab, AE/GES bilgi Shorts'u, Kara Kutu özetleri.

## B) Aday araçlar — @github.signals taraması (14 Kas 2026, 486 videodan 93 video aracı)
Durum: hepsi **aday**; hiçbiri kurulmadı, lisans/yıldız doğrulanmadı. Video linki: `https://www.tiktok.com/@github.signals/video/<id>`

### Otomatik üretici (14)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| Tek Konudan Tam Video (kolaj) | Tek konu ver: senaryo, seslendirme, müzik, altyazı ve animasyonlu kolaj videoyu kendisi yapar. | — | Antik, Kozmos, Ömür | 7667950607357037844 |
| 5 sn Sesten Kâğıt-Kolaj B-roll | Kısa seslendirmeyi animasyonlu kâğıt-kolaj ara görüntüye çevirir. | — | Antik, TarihDM | 7665969901919603989 |
| Riso B-roll | Düz metin senaryoyu risograf tarzı animasyonlu ara görüntüye çevirir. | — | Antik, CutkodA | 7697212103584648455 |
| Konudan Kâğıt Kesik Video | Herhangi bir konuyu 3D kâğıt-kesik görünümlü dikey videoya çevirir. | — | Antik, Ömür | 7704559054026198293 |
| Viral Videodan 100 Versiyon | Bir viral videoyu tek komutla yüz farklı yeni versiyona çevirir. | — | CutkodA, Kozmos | 7685671868946337045 |
| Videonun Stilinde Yeni Video | Beğendiğin videoyu verirsin, aynı görsel stilde yepyeni video kurar. | — | Antik, Kozmos, CutkodA | 7691487242317008134 |
| Stickman — Önce Yönetmen | Rastgele klip yerine önce yönetmen gibi çekim planı kurup video üretir. | evet | Antik, TarihDM | 7680924406671232277 |
| Slopus — Yerel Film Stüdyosu | Tam bir YZ film stüdyosunu kendi makinede çalıştırır. | evet | Antik, KaraKutu | 7707205713549987090 |
| Fuobe — Açık Yaratıcı Stüdyo | Kendi ekran kartını profesyonel görsel/video stüdyosuna çevirir. | evet | Antik, Kozmos | 7707041826062077205 |
| Freefield — Açık Kaynak Higgsfield | Higgsfield stüdyosunu ComfyUI üzerinde ücretsiz yeniden kurar. | evet | Antik, TarihDM, Kozmos | 7701943149198855444 |
| CanvasAnvil | Tek cümleden profesyonel görsel/medya seti üretir. | evet | CutkodA, AE/GES | 7703952998921276692 |
| design-agent — Markaya Uygun Video | Sohbet ederek marka kurallarına uygun video üretir. | — | AE/GES, CutkodA | 7705055435065216277 |
| A-T-A-S — Sahne Hafızalı Video | Video üretirken nesnelerin yerini hatırlar, sahne tutarlı kalır. | evet | Antik, TarihDM | 7699207705986108693 |
| SolarRenderer — Eskizden Video | Kaba eskizi saniyeler içinde videoya çevirir. | evet | AE/GES | 7699025253049060616 |

### YZ video modeli (5)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| FreeVideo — Bilgisayarda YZ Video | Büyük sunucu isteyen video modelini tek PC'de çalıştırır. | evet | Antik, Ambient, Kozmos | 7702171232925388040 |
| Code Video Model — Düzenlenebilir 3D Video | Metinden etkileşimli, düzenlenebilir 3D video üretir. | evet | Kozmos, AE/GES | 7695783673894866196 |
| WorldPlay2 — Oynanabilir Dünyalar | Hareketi senin yönettiğin etkileşimli video dünyaları üretir. | evet | Kozmos | 7700360101860773127 |
| MiniMax H3 Video Brief | Basit istemi yapılandırılmış sinematik video brief'ine çevirir. | — | Antik, Ambient | 7690561346248690945 |
| Motionmaxxing | Sıradan YZ videosunun hareketini düzelten ajan skill'i. | — | Antik, Kozmos | 7695636769622019334 |

### Kurgu / edit (14)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| SceneFlow — Senaryo-Ekran Senkronu | YZ videosu için hata ayıklayıcı: senaryo ile görüntüyü eşler. | — | Antik, KaraKutu | 7684654396218690837 |
| Herk Edit Kit | Ajanın videonun zor kurgu işini yapmasını sağlar. | — | Antik, CutkodA | 7699498166365768968 |
| Kendi Kurgusunu İzleyen Editör | Konuşan kafa videosunu keser, sonucu izleyip kendini düzeltir. | — | CutkodA | 7691242849899269377 |
| Kodlama Ajanları İçin Video Editörü | Videoyu tıklayarak değil kodla kurgular (HyperFrames ailesi). | — | Antik, Kozmos, AE/GES | 7681672450941275410 |
| HyperFrames | HTML, CSS ve GSAP ile tekrar üretilebilir videolar. | — | Antik, Kozmos, AE/GES | 7679625779331730704 |
| Showtime — Ajanlar İçin Yerel Stüdyo | Kodlama ajanı kendi videosunu yönetip kurgular. | — | Antik, AE/GES | 7693059415259221254 |
| Yerel Video Editör (altyazılı) | Videoyu buluta yüklemeden keser, kırpar, altyazı ekler. | — | CutkodA | 7685766471728909586 |
| WolfCut — Filigransız CapCut | Ücretsiz açık kaynak masaüstü video editörü. | — | CutkodA | 7679382624837569812 |
| Donkey Cut | Yan panelde YZ yaratıcı yönetmenli video editörü. | — | CutkodA | 7676484460098915600 |
| Openvid — Ekran Kaydından Demo | Ham ekran kaydını profesyonel ürün tanıtımına çevirir. | — | AE/GES, CutkodA | 7679979556463217928 |
| SCM — Videoda Saniye Bul | Videolarında aradığın anı saniyesiyle bulur (yerel). | — | Antik, CutkodA | 7693181430750252309 |
| Watch Skill | YZ ajanına videoyu gerçekten izleme yeteneği verir. | — | Antik | 7659646970830572820 |
| YZ İyileştirme Karşılaştırıcı | Videoya yapılan YZ iyileştirmesini önce/sonra gösterir. | evet | Kozmos | 7683365700357868821 |
| DLSS-5 Tarzı Foto/Video İyileştirme | Fotoğraf ve videoları yapay zekâyla netleştirir. | evet | Antik, Kozmos | 7680752865891077383 |

### Kodla animasyon (24)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| Code Animation Prompts — 341 Stil | Tek tıkla 341 kod-animasyon stili istem kütüphanesi. | — | Antik, Kozmos, AE/GES, Ömür | 7704015552091639048 |
| Art Motion — 35 Dönem | Durgun görselleri saf kodla 35 sanat döneminde canlandırır. | — | Antik, Tablo | 7694152763827031316 |
| Animate — Claude İçin Kod Animasyonu | Metin isteminden kodla çizilen animasyon. | — | Antik, Ömür | 7694807917526076680 |
| Claude Animation Skill — El Çizimi | Kodla el çizimi görünümlü animasyon. | — | Antik, Ömür | 7702198344969424129 |
| claude-motion | Ajanın profesyonel motion graphics kodlaması. | — | AE/GES, Kozmos, CutkodA | 7698244563021892885 |
| MG Styles Fifteen | Motion design stil arşivi. | — | AE/GES, Kozmos | 7693415700907560213 |
| Mortiflix — Yerel Motion Stüdyosu | Bilgisayarı motion design stüdyosuna çevirir. | — | AE/GES, CutkodA | 7694998197990657300 |
| Framefields | Kodla tüm filmi ekran kartında render eder. | evet | Kozmos | 7694247512147840274 |
| ff-tracking — Kodla Kamera | Sinematik kamera hareketini kodla üreten video üretici. | — | Kozmos, AE/GES | 7695267119914667270 |
| ManimGX | Matematik/bilim videolarını hızlı render eden animasyon motoru. | — | Kozmos | 7695514453940489493 |
| anidoodle | Çizimleri çizgi çizgi canlandıran kod kütüphanesi. | — | Antik, Ömür | 7689640651016719617 |
| Elde Basılmış Görünüm | Dijital animasyonu el baskısı gibi gösterir. | — | Antik, Tablo | 7688882553373199634 |
| line-art-animation | İnce mürekkep çizgili yaşayan sokak, gün→gece (stil 21). | — | Antik, Ömür, AE/GES | 7706819348203162901 |
| Papermorph | Durgun PDF/ders kitabını canlı animasyona çevirir. | — | Kozmos, AE/GES | 7693087860576161030 |
| His Tarifinden Web Animasyonu | Animasyonun hissini anlatırsın, sayfaya kurar. | — | AE/GES, CutkodA | 7665361896983317781 |
| Reanimate | Herhangi bir sitedeki animasyonu kopyalayıp kodlar. | — | AE/GES | 7703432270207520052 |
| Shader Skills | Ajanların çalışan grafik shader yazması. | — | Kozmos | 7698447848702053640 |
| Ajanlara Gerçek Grafik Becerisi | Kodlama ajanlarına grafik/çizim yeteneği kazandırır. | — | Kozmos, AE/GES | 7662749440360434965 |
| Claude PXL — Kodla Piksel Sanat | Tek kod dosyasından animasyonlu piksel sahneler. | — | TarihDM, Antik | 7699452005634313492 |
| Diorama — Piksel Sanat Rehberi | Minik 3D piksel diorama sahneleri. | — | TarihDM, Kozmos | 7707308138667494674 |
| Aseprite AI Artist | Aseprite'ta doğrudan piksel sanat çizen araç. | — | TarihDM | 7692954652056243476 |
| Pixel Path | İki gerçek yer arası retro piksel sürüş geçişi. | — | Antik, KaraKutu | 7696909657884921108 |
| Watercolor Playground | Gerçek suluboya fiziğini tarayıcıda taklit eder. | — | Tablo, Ömür | 7694668768848645397 |
| Simüle Yağlıboya YZ | Piksel değil simüle yağlıboya fırçasıyla resim yapar. | — | Tablo | 7692166825672461588 |

### 3D sahne (13)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| Viz3D | Tarihî olaydan makineye her konuyu 3D anlatıma çevirir. | — | Antik, Kozmos, AE/GES | 7707658623580638516 |
| 3Dviz Pro Max | Tek cümleden etkileşimli 3D sahne yapan ajan skill'i. | — | AE/GES, Kozmos | 7705525418605939986 |
| AnyScene — 3D Şehir Bloğu | Bir paragraftan Blender'da 3D şehir bloğu. | — | Antik, AE/GES | 7703403820457512213 |
| Open 3D Skills | Ajanı web 3D efekt uzmanına çevirir. | — | Kozmos, AE/GES | 7703364842069036294 |
| Build World | Tek cümleden oynanabilir 3D dünya. | — | Kozmos | 7688111926898937108 |
| 3DCodeVerse | Modelleme programı olmadan kodla 3D evren. | — | Kozmos | 7697581624854056213 |
| Anatomy — Çalışan Makineler | Kavramları patlatılabilir etkileşimli makinelere çevirir. | — | AE/GES, KaraKutu | 7695420843052109077 |
| Teardown Simulator | Makineyi çalıştırıp parçalarına ayırır (bizde skill var). | — | AE/GES, KaraKutu | 7702975187456625927 |
| Tarayıcıda Paris/NYC Kur | Blender geometri düğümleri tarayıcıda şehir kurar. | — | Antik | 7693001102786071828 |
| Blender Fransız Evleri | Geometri düğümleriyle tarihî Avrupa kasabası. | — | Antik | 7659132875656285461 |
| El Boyaması Anime Mahalle | Tek görsel kullanmadan gerçek zamanlı anime mahalle. | — | Ömür, Antik | 7670921424684584212 |
| SceneMosaic — Fotoğraftan 3D | Tek iç mekân fotoğrafından 3D sahne. | evet | AE/GES | 7707141625406934280 |
| Aha 3D — Videodan 3D | İç mekân videosunu düzenlenebilir 3D sahneye çevirir. | evet | AE/GES | 7690671727801617682 |

### Karakter / hareket (14)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| ReShot — Çekimi Kopyala | Bir videodaki kamera çekimini oyuncusuz çıkarır, kendi sahnene uygular. | evet | Antik, Kozmos | 7707345564903443719 |
| Henge — Tek Tıkla Karakter Değiştir | Videodaki karakteri tek tıkla değiştiren açık stüdyo. | evet | TarihDM, Antik | 7706130762793258260 |
| MoCha — Video Karakter Değişimi | Videodaki kişiyi yeni karakterle değiştirir. | evet | TarihDM | 7697130762017066258 |
| Openjutsu | Kendini herhangi bir videoya yerel olarak yerleştirir. | evet | CutkodA | 7701730335809342741 |
| Anymove — Tek Videodan MoCap | YZ videosunu rigli 3D karakter hareketine çevirir. | evet | Antik | 7701580340187417864 |
| RGB MoCap | Sıradan videodan temiz 3D karakter animasyonu. | evet | Antik | 7701520016717499669 |
| Motion2MixamoRig | Videodan Mixamo karakterine hareket aktarır. | evet | Antik | 7696144926559472902 |
| prompt2rig | Metinden parmak takipli 3D hareket. | evet | Antik | 7698986834709335316 |
| MotionBricks | İnsan ve robot karakterler için gerçek zamanlı hareket. | evet | Kozmos | 7701397591967190279 |
| Mesh Avatar Studio | Tek görselden hareket eden karakter. | — | TarihDM, Antik | 7693404976885861640 |
| LivLiv Player | Siteye birkaç satırla animasyonlu karakter. | — | CutkodA | 7704890735065042184 |
| Karakterden Oyun Sprite'ı | Tek karakter görselinden animasyonlu sprite seti. | — | TarihDM | 7684114994874764552 |
| AnyCreature | Metinden animasyonlu oyuna hazır 3D yaratık. | evet | Kozmos | 7675746844584070420 |
| Shisei — Poz Kütüphanesi | Görsel araçlarına 280+ manken pozu. | — | TarihDM, Antik | 7704203430671273237 |

### Ses / müzik (6)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| OmniVoice — 600 Dilde Ses Klonu | Herhangi bir sesi 600+ dilde konuşturur (izinli ses). | evet | Antik, Kozmos | 7698711625812970770 |
| Yerel Ses Klonu + Dublaj | Bulut olmadan ses klonu, video dublajı, sesli kitap. | evet | Antik | 7676852531619777808 |
| Audio8 TTS | Cepte stüdyo kalitesinde ses klonlama motoru. | — | Antik, Ömür | 7695745071592770822 |
| YuE2 Studio — Vokalli Şarkı | Vokalli tam şarkı üretir. | evet | Ambient, Kozmos | 7689978837672807701 |
| MiniMax Music Yerel | Stil istemi + sözle yerelde müzik. | evet | Ambient, Kozmos, Ömür | 7676349888791137554 |
| Nota — Ücretsiz DAW | Bilgisayarda çalışan tam müzik stüdyosu. | — | Ambient | 7707462900767640852 |

### Stil / istem (3)
| Araç | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|
| 100+ YZ Sanat Stili | Kopyala-yapıştır 100'den fazla hazır sanat stili. | — | Antik, Tablo | 7689351437351931188 |
| M-Film — 72 Film Rulosu | 72 ikonik film rulosu görünümünü fotoğrafa uygular. | — | Ömür, Antik | 7705432998883134741 |
| Telefonda Sinema Kamera Rig'i | Telefonla sinema kalitesinde kamera hareketi kaydı. | — | CutkodA | 7663915305751629077 |

## B2) Aday araçlar — @install.worthy taraması (14 Kas 2026, 93 videodan 21 video aracı)
Hesap: "What to install next?" (836 takipçi). Durum: hepsi **aday**. Video linki: `https://www.tiktok.com/@install.worthy/video/<id>`. Öne çıkan: Claude Animated Shorts (67,2K izlenme, kodla 3D çizgi film) ve OpenSpline (eski fotoğraf/büst konuşturma → Antik Stüdyo).

| Araç | Kategori | Ne yapar | GPU | Kanal | TikTok id |
|---|---|---|---|---|---|
| Claude Animated Shorts | Kodla animasyon | Hikâyeden 3D çizgi film kısa: boyalı kasaba, mürekkep çizgili karakterler, kayan kamera, sentez müzik; three.js + Remotion, YZ video yok. | — | Antik, Ömür, Kozmos | 7704363342118259999 |
| Opus 5.5 Kodla Reklam Videosu | Kodla animasyon | Claude animasyonu kod olarak yazar, kendi karelerini kontrol eder, gerçek video dosyası çıkarır (~6 dk). | — | AE/GES, CutkodA | 7694779586994769182 |
| OpenFilm | Kurgu / edit | Kodlama ajanını video yapımcısına çevirir; tek cümleyle müzikli video, sonra elle düzeltme. | — | AE/GES, CutkodA, Antik | 7707554986879765790 |
| OpenSpline — Konuşan Portre | Karakter / hareket | Tek fotoğraf + sesle konuşan yüz; 1863 Lincoln fotoğrafı, Mona Lisa, Roma büstü konuşturuldu. | — | Antik, Tablo, Ömür | 7707395422188293389 |
| PSD2Live — Çizimden Canlı Model | Karakter / hareket | Katmanlı tek çizimi göz kırpan, saç sallayan, mimik yapan VTuber modeline çevirir. | — | CutkodA, TarihDM | 7706743218758487327 |
| Ava — Tarayıcıda 3D Konuşan Yüz | Karakter / hareket | Sesinle konuşan 3D YZ yüzü; ses modeli tarayıcıya iner, internetsiz çalışır. | — | CutkodA | 7706969385944091934 |
| Ara 3D Gen | Karakter / hareket | Birkaç dokunuşla gerçekçi 3D insan, gerçek mocap ile yürütme, rigli dosya çıkışı. | — | Antik, KaraKutu | 7706372092316454174 |
| HairDeck — 3D Saç | Karakter / hareket | Tek karakter çiziminden kemikli, sallanan 3D saç. | — | TarihDM, CutkodA | 7703291727183908126 |
| FAH — Videodan 3D El | Karakter / hareket | Sıradan videodan her karede 21 eklemli 3D el. | evet | Antik | 7705490031535738142 |
| Idol — Fotoğraftan 3D Nesne | 3D sahne | Tek düz fotoğraftan döndürülebilir 3D nesne. | evet | AE/GES, Antik | 7704917319478185246 |
| LDraw Nova — YZ LEGO | 3D sahne | YZ fikrinden dijital LEGO modeli; parçaların kurulumunu izle, Blender'da düzenle. | — | Kozmos, AE/GES | 7694720418267139359 |
| ArtCraft — Önce Sahneyi Kur | Otomatik üretici | Nesneleri yerleştir, karakteri pozla, kamerayı seç; sonra üret. | evet | Antik, TarihDM | 7694476397242338591 |
| ASCII Sharks | Kodla animasyon | Tamamen harflerden canlı okyanus; köpekbalıkları balık avlar. | — | Kozmos | 7699512914377559327 |
| Pixel Refiner | Kodla animasyon | Piksel sanatı temizler, iyileştirir. | — | TarihDM | 7679928103656852766 |
| Clarity Upscaler | Kurgu / edit | Küçük bulanık görseli netleştirip ayrıntı ekler (ComfyUI, yerel). | evet | Antik, Kozmos | 7701077977504763167 |
| PhotoCraft — Tarayıcıda Photoshop | Kurgu / edit | Açık kaynak Photoshop klonu; tek fırçayla nesne siler. | — | CutkodA, Antik | 7696354410108144927 |
| EmbeddingGemma 2 — İçerikle Video Bul | Kurgu / edit | "Sahilde köpek" yaz, ilgili video/fotoğrafı bulur. | — | Antik, CutkodA | 7695589946546998558 |
| VoiceStudio | Ses / müzik | Yerel ses klonu, dublaj, dikte, sesli kitap çalışma alanı. | evet | Antik | 7686610872550165790 |
| Falcon — Dudaktan Ses Ayırma | Ses / müzik | Dudak hareketine bakıp kalabalıkta tek kişinin sesini ayırır. | evet | CutkodA | 7702326982226332958 |
| Chimera — Fiziksel Ses Simülasyonu | Ses / müzik | Kayıt/YZ ses olmadan akciğer-ses teli-ağız simülasyonuyla konuşma ve şarkı. | — | Kozmos | 7707116421297311007 |
| MapPoster — Harita Posteri | Stil / istem | Şehirden özel harita posteri/duvar kâğıdı (OSM verisi). | — | Antik, KaraKutu | 7702117857814940958 |

## C) Yapım tarzları — @storyboard.co.th taraması (14 Kas 2026, 111 video)
Kaynak: Tayland YZ stüdyosu (145,9K takipçi). Açıklamalarda araç zinciri yazılı. Video linki: `https://www.tiktok.com/@storyboard.co.th/video/<id>`
Ders: viral = **güçlü tarz + tanıdık konu**. Model karşılaştırma düzenli 50–150K. "Nasıl yapılır" ve platform demoları 1–6K'da kalıyor.

| # | Tarz | En iyi (izlenme) | Onların zinciri | Bizim ücretsiz yol (sunucu) | Ücretli kalan | Kanal | TikTok id |
|---|---|---|---|---|---|---|---|
| T1 | Kinetik tipografi / motion grafik | Midnight Monster 240K · Halloween Kinetic MV 96K · Sawasdee 27K | Claude (AE'yi MCP ile yönetir) → Magnific (GPT Image 2.5/Seedream 5) → Suno → ElevenLabs SFX → After Effects | kodla-film-stilleri + HyperFrames/claude-motion (aday) + ffmpeg + kendi müziğimiz | — | Kozmos, Antik, CutkodA | 7697144807822462260 · 7695310242271333640 · 7691625327436533000 |
| T2 | Komik kısa hikâye | Grandma vs Chicken 149K | Claude → GPT Image 2.5 → Seedance 2.5 → Suno → CapCut | Senaryo + görsel ücretsiz | Video modeli | Antik, TarihDM | 7704149996102339847 |
| T3 | Model karşılaştırma (aynı istem, yan yana) | Seedance vs MiniMax 148K · Opus vs GPT-6 Unreal 88K · Seedance/MiniMax/FLUX 77K · Gemini vs Opus MV 65K | Aynı görsel (Nano Banana) → 2–3 video modeli → bölünmüş ekran | Bölünmüş ekran kurgusu ffmpeg | Her modelin kredisi | CutkodA | 7674572560935226631 · 7689820911905639698 · 7679307551388765448 · 7697532065067191560 |
| T4 | Vox tarzı kolaj belgesel — iki tür: **Belgesel** (kâğıt zemin, arşiv foto; ilk ürün Vecihi Hürkuş) ve **Gece/Efsane** (bölüme göre renk teması, AI tam boy figür, kimlik etiketi, ay/sis/kıvılcım/ışıma, madalyon kapanış) | Tuk-Tuk 136K · Thai Rice 91K · Thai Ghosts 9K | Claude → GPT Image 2.5 Flare/Seedream 5 Pro → MiniMax H3 → ElevenLabs v3 → Suno/Artlist → AE/EffectCraft | **Hazır kalıp: aesun `video/vox_kolaj/`** (sahne.html motoru + OKU.md + örnek sahneler); yeni video bu klasörden kopyalanır, `video/vecihi/` değiştirilmez. Fotoğrafı olmayan konu (efsane, mitoloji, gizem) → Gece/Efsane türü | İsteğe bağlı görsel kalitesi (figür görselleri) | Antik, Ömür, Kozmos, KaraKutu | 7697937481471347975 · 7694220303890763016 · 7701668716286676231 |
| T5 | Gerçek görüntü üstüne 2D çizim | 110K · StoryPack 13K | Claude + AE → GPT Image 2.5 → Seedance 2.5 → Illustrator | Stok/drone görüntü + kodla çizgi katmanı (anidoodle aday) | — | Antik, KaraKutu | 7693068517926620434 · 7696443816798096658 |
| T6 | Kâğıt kesik / kolaj stop-motion | Odyssey 88K · Collage Animation 51K | GPT Image ile parça seti → Seedance (Dreamina) | Parça seti + kodla stop-motion (Konudan Kâğıt Kesik Video aday) | — | Antik, TarihDM | 7666704828600454408 · 7655986416987507975 |
| T7 | 3D blocking → YZ video (kamera yönetimi) | How to Direct the Camera 51K · Smartphone ad 47K · 3D→Anime Basketball 20K | Blender/Unreal/Higgsfield 3D Jutsu → görsel → Seedance/Wan 3.0 | Sunucuda Blender ile sahne + kamera yolu | Gerçekçi render | KaraKutu, Kozmos, AE/GES | 7651983922464574727 · 7686084124863434002 · 7692386333695708424 |
| T8 | Karakter tutarlılığı | Character Builder 32K | Claude karakter kartı → GPT Image + Ideogram → Wan 3.0 → AE | Karakter kartı + görsel ücretsiz | Video modeli | TarihDM, S1 | 7695621306569510152 |
| T9 | Claymation / minyatür | StoryTea 20K | Claude → Midjourney + GPT Image → Kling 4.0 → Suno | — | Görsel + video modeli | Ömür, CutkodA | 7685739114645261586 |
| T10 | Ürün reklamı | Şampuan 14K · Sepak Takraw 10K | Seedream/Nano Banana → Seedance/Kling → CapCut | — | Video modeli | AE Sosyal Stüdyo | 7665195970535181575 |
| T11 | Platform demoları (invideo, Topview, Higgsfield, OpenArt) | çoğu 1–6K | Tek platform ajanı | Önerilmez | — | — | — |
| T12 | Sadece Claude + ffmpeg | Sketch→UI 2,8K | Görsel, video, SFX, kurgu hep Claude kodu | Bire bir uygulanabilir | — | CutkodA, AE/GES | 7702000702834412852 |

Katman özeti: İstem neredeyse hep Claude Opus 5.5 · Görsel: GPT Image 2.5 > Seedream 5 Pro > Nano Banana 2.1 · Video: Seedance 2.5 > MiniMax H3 > Wan 3.0 > Kling 4.0 · Müzik: Suno (bazen Artlist) · Ses: ElevenLabs v3/v4 · Kurgu: AE (motion/kolaj), CapCut (hızlı) · 3D: Blender, Unreal 5.
Risk: platform adı/logosu kapakta kullanılmaz; trend müzik yerine kendi müziğimiz.

## Yeni hesap/araç ekleme
- Hesap taraması: Chrome panelinde profil sayfası → sayfayı sonuna kadar kaydır, kart görsellerinin alt metnini topla (TikTok alt metinde başlık + açıklama başı var) → video/animasyon/ses/3D/kurgu ile ilgili olanları seç.
- Her araç aynı sütunlarla (Araç · Ne yapar · GPU · Kanal · kaynak id) uygun kategoriye eklenir; sayfa da güncellenir.
- Tarz taraması (hesap açıklamalarında araç zinciri varsa): Tarz · En iyi (izlenme) · Onların zinciri · Bizim ücretsiz yol · Ücretli kalan · Kanal · id sütunlarıyla C bölümüne eklenir.
- Gerçek kapak görseli (sayfa için): TikTok sunucudan erişilemez; Chrome panelinde profil sayfasında her hedef videonun ekran konumunu (getBoundingClientRect) al, aynı anda ekran görüntüsü çek (scale 0.7, save_to_disk), görüntüyü konumlara göre kırp (oran = görüntü genişliği / innerWidth), 150 px JPEG yap, sayfaya base64 göm. Sayfadaki her kartta: kodla stillerde canlı gerçek önizleme, araç ve tarzlarda gerçek kapak + "▶ Videoyu izle".
- Kurulan araç: satırın sonuna "✔ kuruldu (tarih, repo, lisans, yıldız)" yaz; reddedilen: "✖ neden".