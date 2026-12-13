# clipit-core

Shared core of [ClipIt](https://github.com/yuriti/clipit) and its tools: settings, model access (OpenAI-compatible servers including OpenRouter, Claude, Gemini, the Codex CLI and the Claude Code CLI), keys in the system keychain or encrypted in a file, system checks and the contract tools use to plug into `clipit`. Speech recognition and 9:16 rendering come next.

You normally do not install it directly: it comes with `clipit` and every tool.

License: MIT

## Changelog

The ClipIt window shows the entries newer than the installed version before an update: one `### <version>` per release,
one `- ` line per change, plain text.

### 0.3.0
- ClipIt shows when a failed request used your balance and avoids retrying it automatically.

### 0.2.0
- Links download without signing in: every request to the server carries the app key and a hash of the computer's id (`appkey`, `device`); see PRIVACY.md.

### 0.1.1
- The captions check waits for a slow first start of ffmpeg; Python 3.11 or newer.

### 0.1.0
- First build.
