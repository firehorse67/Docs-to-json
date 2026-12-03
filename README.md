# DOCX to JSON Converter

A self-contained web application (`index.html` plus a vendored parser) that converts Microsoft Word (`.docx`) documents into clean, structured JSON completely locally in the browser—automatically ignoring all embedded images and media.

## Features

- **100% Client-Side & Offline**: Uses the browser `FileReader` API and [Mammoth.js](https://github.com/mwilliamson/mammoth.js) 1.13.0, vendored in `vendor/` (BSD-2-Clause). The app makes no network requests, and a Content-Security-Policy blocks any (`connect-src 'none'`).
- **Images & Media Ignored**: Strips image nodes from the document AST before HTML conversion (with a no-op `convertImage` safeguard), avoiding Base64 conversion and JSON bloat.
- **Sequential Document Schema**: Preserves the original order of headings (`h1`–`h6`), paragraphs, ordered/unordered lists, and tables.
- **Flexible Table Formatting**: Toggle live between **Key-Value Objects** (first row as keys) and **2D Arrays** (raw rows & cells).
- **Robust Edge-Case Handling**:
  - Multi-paragraph table cells joined with `\n`
  - Empty cells preserved as `""` to maintain column alignment
  - `colspan` and `rowspan` expanded cleanly via an occupancy matrix
  - Non-breaking spaces and excess whitespace cleaned while keeping intentional line breaks
  - Extension and magic-byte validation for unsupported files (`.doc`, `.pdf`, corrupted/encrypted archives)
- **Wiki Note Output**: Switch the output format to **Wiki Note** to produce `{ title, content, tags, date? }` for the Wiki's JSON note import (one note, or one note per top-level section).
  - `title` is the document's single Heading 1, otherwise the file name; `content` is Markdown keeping bold, italics, links, lists and tables.
  - Typed bullets (`•`) become Markdown list items, nested under items ending with a colon (optional).
  - Short unpunctuated lines that introduce bullets become sub-headings (optional).
  - Tags are comma-separated; spaces become hyphens so they work with `#label` search. Downloads as `<name>.wiki.json`.
- **One-Click Copy & Download**: Syntax-highlighted live JSON preview, Copy to Clipboard (with `file://` fallback), and Download `.json` named after the original `.docx` file.

## Usage

Open `index.html` directly in any modern browser—no build step or local server required.

## Desktop launcher (KDE Plasma / Linux)

`DOCX-to-JSON.desktop` opens the app in its own Chrome window (`--app`) with its own icon and taskbar entry. Install it into the application menu:

```bash
cp DOCX-to-JSON.desktop ~/.local/share/applications/
```

If the app lives somewhere other than `/path/to/Docs-to-json`, edit the `Exec`, `Icon` and `StartupWMClass` lines first (`StartupWMClass` must match the `--app` URL).

## Installing as a PWA

When served over HTTPS (or `localhost`), the app is an installable PWA: `manifest.webmanifest` plus `sw.js`, which caches everything for offline use. In Chrome or another Chromium browser, choose **Install app**. On Linux this adds the app to the application menu, and it registers as a handler for `.docx` files. Firefox does not install PWAs on Linux. Opened via `file://`, the manifest and service worker are skipped and the app still works fully.

When changing any cached file, bump `CACHE` in `sw.js` so installed copies update.

## Icons

`icons/docx-json.svg` is the master artwork; `icons/generate_icons.py` (Pillow) draws the same design to produce the PNG icons, maskable icons and `favicon.ico`. Keep the two in step and re-run the script after changing the design.
