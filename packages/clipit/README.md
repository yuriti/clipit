# clipit

ClipIt: one command and one window for open-source clippers for long Twitch and YouTube streams that run on your own computer. Pick the tools you need; they plug into `clipit` on their own.

```bash
uv tool install "clipit-app[vodcut]"
```

```bash
clipit serve
```

The first run from a terminal also puts an ClipIt icon on this computer (Applications on macOS, the desktop and Start menu on Windows, the applications menu on Linux): from then on start ClipIt by double-clicking it. ClipIt opens in its own window, like any program; closing the window quits it (while jobs run it asks whether to go on in the background). To remove ClipIt: Settings → System → Remove ClipIt, or `clipit uninstall` (your clips stay unless you add `--data`).

```bash
clipit doctor
```

| Command | What it does |
|---|---|
| `clipit list` | installed tools and the ones you can add |
| `clipit add vodcut` | add a tool |
| `clipit doctor` | check this computer and say what to fix |
| `clipit serve` | open the page (clips, jobs live, settings) |
| `clipit shortcut`, `clipit shortcut --remove` | the ClipIt icon (made by itself on the first run) |
| `clipit app` | ClipIt in its own window (what the icon runs) |
| `clipit uninstall [--data]` | remove ClipIt from this computer |
| `clipit model set --provider … [--id …]`, `clipit model key [--id …]`, `clipit model show` | add a provider and its key (the window: Settings → Providers) |
| `clipit vodcut …` | a tool's own commands |

**Status: early development.** License: MIT

## Changelog

The ClipIt window shows the entries newer than the installed version before an update: one `### <version>` per release,
one `- ` line per change, plain text.

### 0.3.0
- The app is now called ClipIt. On first launch, you can see how much space you need and follow the speech recognition download.
- Send a clip to a linked TikTok account as a draft and finish posting in TikTok.

### 0.2.0
- Links (YouTube, Twitch) download without signing in; what the server learns: PRIVACY.md.

### 0.1.1
- Windows ZIP: a double click on ClipIt.exe opens ClipIt, also with Smart App Control on; no start script any more.
- Fixes in building the Windows installer and checking the Intel Mac app; Python 3.11 or newer.

### 0.1.0
- First build: ClipIt in its own window with Home, Plugins, Settings and the phone by QR code.
- Settings → AI: connect the AI with your own key or for free on this computer (the StreamMoment account is coming soon); Settings → AI steps: pick which AI does each step.
- VodCut: a stream recording or a file in, vertical clips with captions and the streamer's webcam out, plus a recap.
- Requests wait in a queue; updates and plugins are installed from the window.
- Settings → About: what's new, the ClipIt core, what is coming, and support for the project.
