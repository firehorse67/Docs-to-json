# DOCX to JSON Converter

A self-contained, single-file web application (`index.html`) that converts Microsoft Word (`.docx`) documents into clean, structured JSON completely locally in the browser—automatically ignoring all embedded images and media.

## Features

- **100% Client-Side**: Uses the browser `FileReader` API and [Mammoth.js](https://github.com/mwilliamson/mammoth.js) loaded via CDN (`jsDelivr` with `cdnjs` fallback). Zero server uploads.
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
