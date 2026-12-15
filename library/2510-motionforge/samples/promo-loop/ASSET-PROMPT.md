# Asset prompts (one prompt = one message to GPT, just copy-paste)

Save each result as a transparent PNG at `assets/gen/<id>.png` — **the file name is the block title**, so no renaming needed. Run every prompt in the **same GPT chat** so the style, palette, and lighting stay consistent. Sizes are set per role (hero/device large, small ornaments smaller); keep at least the stated pixels so close-ups stay sharp.

Shared art direction (already baked into every prompt): flat vector, clean geometric shapes, matte solid colours, no gradients, no outlines, no 3D. Palette limited to electric blue `#4C8DFF`, deep navy `#101322`, warm amber `#FFB86B`, soft blue `#9DBEFF`, off-white `#F4F7FF`.

If GPT returns a non-transparent image: add `Export as a PNG with a real transparent alpha channel, not a white or checkerboard background.` If it is still white, send it here and I will key it out.

---

## emblem

```
Create a flat vector illustration of a rounded play-button emblem: a soft-cornered squircle badge in electric blue #4C8DFF with a warm amber #FFB86B play triangle in the centre and a thin off-white inner ring. Style: clean geometric shapes, soft rounded forms, matte solid colours, one flat shade per surface, no gradients, no outlines, no texture, no 3D. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B, soft blue #9DBEFF and off-white #F4F7FF. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no watermark. Square 2048 x 2048.
```



## card-mountain

```
Create a flat vector illustration of a rounded image card with a thin off-white #F4F7FF frame, showing a simple flat mountain landscape scene inside: two soft-blue #9DBEFF peaks, an electric blue #4C8DFF sky band and a small warm amber #FFB86B sun. The card is a swappable media asset. Style: clean geometric shapes, matte solid colours, no gradients, no outlines, no texture, no 3D. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B, soft blue #9DBEFF and off-white #F4F7FF. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no watermark. Square 2048 x 2048.
```

## card-portrait

```
Create a flat vector illustration of a rounded image card with a thin off-white #F4F7FF frame, showing a friendly fictional cartoon portrait inside: a simple geometric face with soft-blue #9DBEFF background, deep navy #101322 hair and natural skin tone. The card is a swappable media asset. Style: clean geometric shapes, matte solid colours, no gradients, no outlines, no texture, no 3D. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B, soft blue #9DBEFF, off-white #F4F7FF and natural skin tones. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no watermark. Square 2048 x 2048.
```

## card-product

```
Create a flat vector illustration of a rounded image card with a thin off-white #F4F7FF frame, showing a single side-view sneaker inside: off-white body, electric blue #4C8DFF sole and warm amber #FFB86B laces on a soft-blue #9DBEFF panel. The card is a swappable media asset. Style: clean geometric shapes, matte solid colours, no gradients, no outlines, no texture, no 3D, no logos. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B, soft blue #9DBEFF and off-white #F4F7FF. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no watermark. Square 2048 x 2048.
```

## device

```
Create a flat vector illustration of a minimalist laptop seen from a slight three-quarter front angle, deep navy #101322 body with rounded corners and a thin bezel, the screen filled with a simple abstract flat motion composition: a few electric blue #4C8DFF and warm amber #FFB86B rounded bars and a soft-blue #9DBEFF circle. Style: clean geometric shapes, matte solid colours, no gradients, no outlines, no texture, no 3D. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B, soft blue #9DBEFF and off-white #F4F7FF. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no watermark. Square 2048 x 2048.
```

## gear

```
Create a flat vector illustration of a single chunky rounded gear, electric blue #4C8DFF with a deep navy #101322 centre hole and a thin off-white #F4F7FF rim, representing the render engine. Style: clean geometric shapes, matte solid colours, one flat shade per surface, no gradients, no outlines, no texture, no 3D. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B, soft blue #9DBEFF and off-white #F4F7FF. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no watermark. Square 2048 x 2048.
```


## phone

```
Create a flat vector illustration of a smartphone in vertical orientation, exact front view, perfectly vertical and undistorted, deep navy #101322 body with rounded corners and a thin bezel, the screen filled with a simple abstract vertical reel composition: stacked electric blue #4C8DFF and warm amber #FFB86B rounded bars on a soft-blue #9DBEFF field. Style: clean geometric shapes, matte solid colours, no gradients, no outlines, no texture, no 3D. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B, soft blue #9DBEFF and off-white #F4F7FF. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no watermark. Portrait 1080 x 1920.
```

## logo

Logo mark only, no letters (GPT mangles text — the "MotionForge" wordmark is set in the live font at build time, not generated).

```
Create a flat vector app-logo mark (icon only, no text): a rounded-square badge in electric blue #4C8DFF with a warm amber #FFB86B play triangle centred inside, a thin off-white #F4F7FF inner border, and a single small off-white four-point sparkle at the top-right of the triangle. Bold, simple, iconic, balanced. Style: clean geometric shapes, matte solid colours, one flat shade per surface, no gradients, no outlines, no texture, no 3D. Palette limited to electric blue #4C8DFF, deep navy #101322, warm amber #FFB86B and off-white #F4F7FF. Subject centred with generous empty margin, transparent background (PNG with alpha), no background shapes, no floor, no shadow, no text, no letters, no watermark. Square 2048 x 2048.
```

---

## When the PNGs are in `assets/gen/`

Tell me "assets ready". I check each one (real alpha, centred, sharp enough for close-ups), bind them to the config by `id`, and build the promo: assets floating with parallax and depth, the camera moving across a restrained dark studio, the crystal and wand forging the cards into a finished video. No gradient wallpaper.
