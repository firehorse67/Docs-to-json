# DOCX to JSON Converter

A self-contained web application (`index.html` plus a vendored parser) that converts Microsoft Word (`.docx`) documents into clean, structured JSON completely locally in the browser—automatically ignoring all embedded images and media. It can also produce Markdown note objects ready to import into note-taking and wiki apps.

**Try it: [docs-to-json.gorey-media.workers.dev](https://docs-to-json.gorey-media.workers.dev/)** (also mirrored on [GitHub Pages](https://firehorse67.github.io/Docs-to-json/)). Files are processed in your browser and never uploaded.

![Structured JSON output for a sample meeting document](docs/screenshot-json.png)

## Features

- **100% Client-Side & Offline**: Uses the browser `FileReader` API and [Mammoth.js](https://github.com/mwilliamson/mammoth.js) 1.13.0, vendored in `vendor/` (BSD-2-Clause). Your files are never sent anywhere. The hosted copy at [json.goreyapps.com](https://json.goreyapps.com) counts visits with Google Tag Manager (`GTM-T686C64L`, loaded by `analytics.js`); any other copy, including one opened from disk, makes no network requests. A Content-Security-Policy only lets requests reach Google Analytics and Tag Manager.
- **Images & Media Ignored**: Strips image nodes from the document AST before HTML conversion (with a no-op `convertImage` safeguard), avoiding Base64 conversion and JSON bloat.
- **Sequential Document Schema**: Preserves the original order of headings (`h1`–`h6`), paragraphs, ordered/unordered lists, and tables.
- **Flexible Table Formatting**: Toggle live between **Key-Value Objects** (first row as keys) and **2D Arrays** (raw rows & cells).
- **Robust Edge-Case Handling**:
  - Multi-paragraph table cells joined with `\n`
  - Empty cells preserved as `""` to maintain column alignment
  - `colspan` and `rowspan` expanded cleanly via an occupancy matrix
  - Non-breaking spaces and excess whitespace cleaned while keeping intentional line breaks
  - Extension and magic-byte validation for unsupported files (`.doc`, `.pdf`, corrupted/encrypted archives)
- **Markdown Notes Output**: see below.
- **One-Click Copy & Download**: Syntax-highlighted live JSON preview, Copy to Clipboard (with `file://` fallback), and Download `.json` named after the original `.docx` file.

## Markdown notes output

Switch the output format to **Markdown Notes** to produce note objects in a shape many note-taking and wiki apps can import:

```json
{
  "title": "Community Garden Committee Meeting",
  "content": "## Attendance\n\nEight members attended; two apologies were received.\n\n## Decisions\n\n- Approve the new raised beds:\n  - Four beds along the north fence\n  ...",
  "tags": ["garden", "committee", "minutes"],
  "date": "2026-11-14"
}
```

- **`title`**: the document's only Heading 1, otherwise the file name.
- **`content`**: Markdown. Bold, italics, links, lists (with nesting) and tables are kept. Remaining headings are shifted so the highest level becomes `##`, since the note title takes the place of `#`.
- **`tags`**: from the comma-separated Tags field. Spaces become hyphens so each tag works with `#tag` syntax.
- **`date`** (optional): `YYYY-MM-DD`, included only when set.
- **One note or one per section**: a single object, or an array of objects split at each top-level section (titled `Document title — Section`).
- **Typed bullets**: lines starting with a typed `•`, `▪`, `-` or similar (common in text pasted from other tools) become Markdown list items. Optionally, items following one that ends with a colon are nested under it.
- **Sub-headings**: optionally, short unpunctuated lines that introduce a run of bullets become sub-headings.
- Downloads as `<name>.notes.json`. Your output choices are remembered between visits.

![Markdown notes output with tags and date](docs/screenshot-notes.png)

## Usage

Open `index.html` directly in any modern browser—no build step or local server required. To keep a local copy, clone the repository or download it as a ZIP (**Code → Download ZIP**) and extract it somewhere permanent.

## Installing on Linux (KDE Plasma and other desktops)

`DOCX-to-JSON.desktop` is a template launcher that opens the app in its own Chrome window (`--app`) with its own icon and taskbar entry. From the app's folder, fill in the paths and install it into the application menu:

```bash
sed -e "s|@APP_DIR@|$PWD|g" -e "s|@APP_CLASS@|$(printf %s "$PWD" | tr / _)|g" DOCX-to-JSON.desktop > ~/.local/share/applications/DOCX-to-JSON.desktop
```

Re-run it if you move the folder. To use Chromium or Brave instead of Chrome, change `google-chrome-stable` in the installed file; `StartupWMClass` may then need adjusting so the window groups under the launcher.

## Installing on Windows

Run these commands in PowerShell from the app's folder (the one containing `index.html`). They add **DOCX to JSON** to the Start menu, opening the app in its own Microsoft Edge window:

```powershell
$url  = ([Uri](Resolve-Path .\index.html).Path).AbsoluteUri
$edge = @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe",
          "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe") |
        Where-Object { Test-Path $_ } | Select-Object -First 1
$lnk  = Join-Path ([Environment]::GetFolderPath('Programs')) 'DOCX to JSON.lnk'
$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)
$s.TargetPath   = $edge
$s.Arguments    = "--app=$url"
$s.IconLocation = (Resolve-Path .\icons\app.ico).Path
$s.Description  = 'Convert Word documents to JSON or Markdown notes'
$s.Save()
```

To use Chrome instead, set `$edge` to the path of `chrome.exe` (usually `C:\Program Files\Google\Chrome\Application\chrome.exe`). Right-click the new Start menu entry to pin it to Start or the taskbar. Re-run the commands if you move the folder; to remove the shortcut:

```powershell
Remove-Item (Join-Path ([Environment]::GetFolderPath('Programs')) 'DOCX to JSON.lnk')
```

These commands use standard Windows APIs but haven't been tested on a Windows machine yet.

## Installing as a PWA

The [hosted copy](https://docs-to-json.gorey-media.workers.dev/) (or any copy served over HTTPS or `localhost`) is an installable PWA: `manifest.webmanifest` plus `sw.js`, which caches everything for offline use.

- **Chrome** (Windows, Linux, macOS): ⋮ menu → **Cast, save, and share → Install page as app**, or the install icon in the address bar.
- **Edge** (Windows): ⋯ menu → **Apps → Install this site as an app**.

Installing adds the app to the Start menu or application menu and registers it as a handler for `.docx` files ("Open with"). Firefox does not install PWAs. Opened via `file://`, the manifest and service worker are skipped and the app still works fully.

Page loads go to the network first, so a new version appears as soon as it is deployed; everything else is served from the cache. When changing any cached file other than the page, bump `CACHE` in `sw.js` so installed copies update.

Each address is a separate app to the browser, so install from one copy only.

## Hosting on Cloudflare

The app is served by Cloudflare Workers as static files, with no server code. Workers Builds deploys it automatically whenever `main` changes on GitHub.

- `wrangler.jsonc` publishes the repository root as the site.
- `.assetsignore` keeps everything that isn't part of the site off it: the `.git` folder (which Workers, unlike Pages, does not skip by itself), the README, screenshots, the Linux launcher and the icon script.
- `_headers` sends security headers: the same Content-Security-Policy as the page's `<meta>` tag plus `frame-ancestors 'none'`, which stops other sites from embedding the app. The service worker gets its own policy allowing same-origin fetches, so it can cache the app.

To set up your own copy: in the Cloudflare dashboard, open **Workers & Pages → Create → Import a repository**, connect GitHub and choose this repository. Leave the build command empty and keep the deploy command as `npx wrangler deploy`. To try it locally first, run `npx wrangler dev`.

## Icons

`icons/docx-json.svg` is the master artwork; `icons/generate_icons.py` (Pillow) draws the same design to produce the PNG icons, maskable icons, `favicon.ico` and the Windows `app.ico`. Keep the two in step and re-run the script after changing the design.
