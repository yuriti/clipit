# VodCut

Open-source VOD clipper for long streams, by [StreamMoment](https://github.com/yuriti/clipit): a 6–12 hour Twitch or YouTube recording in, 6–30 vertical clips with captions and the streamer's webcam out, plus a 20–30 minute recap. Runs on your own computer; no strong graphics card needed.

```bash
uv tool install "clipit-app[vodcut]"
```

**Status: early development.** License: MIT

## Changelog

The ClipIt window shows the entries newer than the installed version before an update: one `### <version>` per release,
one `- ` line per change, plain text.

### 0.3.0
- VodCut uses prompts 1.2.0 for clip scoring and recaps. The selection rules stay the same.

### 0.2.0
- Links (YouTube, Twitch) download without signing in.

### 0.1.1
- Released together with ClipIt 0.1.1; Python 3.11 or newer.

### 0.1.0
- First build.
