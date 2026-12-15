# Banner Asset

## Table of Contents

<!-- TOC_START -->

- [Files](#files)
- [Export to PNG for GitHub](#export-to-png-for-github)
- [Upload to GitHub](#upload-to-github)

<!-- TOC_END -->


The repository banner is provided as a scalable vector graphic (SVG) and a ready-to-use PNG export.

## Files

- `banner.svg` — source vector file (1280×640).
- `banner.png` — pre-exported 1280×640 PNG for GitHub social preview.

> **Note:** If you edit `banner.svg`, re-export `banner.png` using one of the methods below so both files stay in sync.

## Export to PNG for GitHub

GitHub's social preview image should be **1280×640 pixels** and in PNG or JPG format.

> **Tip for consistent fonts:** The SVG uses `sans-serif` text. If you want the exact font to render everywhere, open the SVG in a vector editor (e.g., Inkscape) and convert the text to paths before exporting to PNG.

### Using a Browser

1. Open `banner.svg` in a modern web browser.
2. Right-click and choose **Save image as...**.
3. Save it as `banner.png`.

### Using Inkscape (command line)

```bash
inkscape banner.svg --export-filename=banner.png --export-width=1280 --export-height=640
```

### Using ImageMagick

```bash
convert -background none -density 96 -resize 1280x640 banner.svg banner.png
```

## Upload to GitHub

1. Go to the repository on GitHub.
2. Click **Settings** → **General**.
3. Scroll down to **Social preview**.
4. Upload the exported `banner.png`.

> If you do not have a GitHub Sponsors or funding page, you can still use the banner for branding.