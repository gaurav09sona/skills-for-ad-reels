# Office-style animated video — koi bhi script daalo, video banao (GitHub par)

## Ek baar ka setup (phone se ho jata hai)
1. github.com par naya repository banao (Private theek hai).
2. **Add file > Upload files**: `kit.zip` aur `script.txt` upload karo, Commit karo. (kit.zip ko unzip mat karna.)
3. **Add file > Create new file**: naam likho `.github/workflows/make-video.yml`, aur `make-video.yml` ka poora text paste karo. Commit karo.

## Video banana
- `script.txt` kholo, pencil dabao, apni script likho, Commit karo. Video apne aap banna shuru ho jati hai.
- Ya: **Actions > Make video > Run workflow** (quality: `preview` tez/chhoti, `full` HD/dheere).
- Taiyar hone par (preview ~15-30 min): repo ke **Releases** mein `final.mp4`, ya Actions run ke neeche **Artifacts > video**.

## script.txt kaise likhein
Sirf narration likho (Hindi ya English). Upar ye optional lines de sakte ho:
```
voice: hi-IN-MadhurNeural      (Hindi male; female: hi-IN-SwaraNeural; English: en-US-GuyNeural / en-US-JennyNeural)
rate: +10%                     (bolne ki speed)
sign: CAREER | DEVELOPMENT ROOM  (darwaze par likha text)
day: 18                        (calendar ka number)
hero: lady                     (main character; warna script se apne aap)
```
Beech mein `[night]` likho to wahan se raat wali neeli light + lamp aa jati hai, `[day]` se wapas din.
Hook pehle 1 line mein rakho, 45-65 second (150-250 shabd) sabse achhe chalte hain.

## Video khud kya karti hai
Script ko phrases mein todti hai (har ~1.5-3 sec par naya shot), keywords se expression/action chunti hai (khush, gussa, hairan, udaas...), ghadi/calendar/darwaze jaise props par insert shots daalti hai, camera push-in/arc chalata hai, neeche bold captions 1-3 shabd ke, aawaz -14 LUFS par.

## Abhi ki hadein (sach-sach)
- Maine yahan kuch frames render karke dekhe, par poori video GitHub par pehli baar chalegi. Pehli run mein koi chhoti galti aa sakti hai: red cross ka text mujhe bhej dena.
- Background music nahi hai (sirf aawaz). Set ek hi office room hai (hara brick, neeli carpet, desks, darwaza, ghadi, calendar, window).
- Aawaz Microsoft/Google TTS se aati hai; word timing Hindi mein kabhi thodi andaazi ho sakti hai.
- Original video ka bilkul 1:1 copy nahi, usi tarah ka style hai.
