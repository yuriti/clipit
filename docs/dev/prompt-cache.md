# Prompt caching with StreamMoment

OpenAI bills a cached start of a prompt much cheaper, when that start is byte-identical across calls and at least
1024 tokens long. SMTV tells our server where the static part of a prompt ends, so the server can cache it.

## The request field

`POST /api/smtv/model/call` may carry `prompt_cache_until`: an integer, the number of characters (Unicode code points;
the static parts hold none outside the BMP, so UTF-16 units count the same) at the start of `prompt` that are static.
`prompt[:prompt_cache_until]` is the static part. It is sent only when that part is at least 3000 characters
(`STREAMMOMENT_CACHE_MIN_CHARS`), otherwise it is left out. The text of `prompt` is the same with or without it.

3000 characters of English are about 750 tokens, below OpenAI's 1024: the field says where the static part ends, not
that OpenAI will cache it.

In the code the prompt is built as `Prompt(static, data)` (`smtv_core/llm/prompt.py`). A new agent, or a new way of
building a prompt, puts everything static first and marks it there.

## Audit (prompts 1.1.0; lengths in characters)

| Agent | Static start | Per-call data inside the static text | Field sent |
|---|---|---|---|
| scan (and its repair) | 2,747 | no | no: too short |
| rating | 9 | yes: `{channel}`, `{context}` in the first line | no |
| fit (and its repair) | 15,355 | no | yes |
| recap | 194 | yes: `{channel}`, `{title}`, `{date}`, `{duration}` in the second line | no |
| layout (also the recap's webcam look) | 7,010 | no | yes |
| banner | 2,606 | no | no: too short |
| critic (one video or a group) | 4,515 / 4,420 | no | yes |

The critic's static part has two variants, by the person's «peak lines» setting; each is cached on its own.

## Proposed for the next prompts version (not done here: prompt text changes only in the prompts repository)

- `vod/pass2-prompt.txt`: move `Channel: {channel}, {context}.` out of the first line to the end of the file, before the
  episodes. The rest of the file (about 4,000 characters) then becomes a static start.
- `vod/recap-prompt.txt`: move the `Streamer's channel: …` line and the muted segments line next to `Episodes:`, after
  the rules. About 3,000 characters become static.
- Then mark both where they are filled (`pass2.run`, `recap/story.py::prompt`).
- Keep each agent's anchor sentence unchanged: the server checks for it (`tests/test_account.py::ANCHORS`).

## What the server should know

- The answer schema and the images are not part of `prompt`. If the server puts the schema before the prompt at
  OpenAI, a schema that changes between calls breaks the cache: the critic's group schema names the videos of the
  group, so it differs with the group's size.
- Calls of one agent with different models do not share a cache.
