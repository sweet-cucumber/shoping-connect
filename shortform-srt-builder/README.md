# Shortform SRT Builder

A free, browser-only tool that turns a written script into an `.srt` subtitle file with **estimated** timings for YouTube Shorts, TikTok and Reels.

Live: https://sweet-cucumber.github.io/shoping-connect/shortform-srt-builder/

## What it does

- Splits a pasted script into short captions (by sentence, or by line breaks).
- Shares a total duration across captions proportional to character count.
- Lets you edit start/end times and caption text, split/merge captions, add/delete captions.
- Shows a 9:16 phone preview and validates errors (empty text, invalid time, end ≤ start, overlap).
- Exports a standard UTF-8 `.srt` file (download or copy).

It does **not** transcribe audio or sync to speech automatically — timing is estimated from script length. Everything runs locally in the browser; nothing is uploaded.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The app page (UI, meta tags, guide) |
| `styles.css` | Styling (dark theme, responsive) |
| `app.js` | Splitting, timing, editing, validation, preview, SRT export |
| `privacy.html` | Privacy policy |
| `robots.txt`, `sitemap.xml` | Search engine basics |

## Run locally

Open `index.html` in a browser, or serve the folder:

```sh
python3 -m http.server 8000
```

## SRT format

```
1
00:00:00,000 --> 00:00:02,400
First caption

2
00:00:02,400 --> 00:00:05,100
Second caption
```

## License

MIT
