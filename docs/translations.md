# Translations

ClipIt's window speaks the language of the system; Settings → Language and theme chooses another one. Every word of the
window lives in files, one per language. Translations come as pull requests, which pass the usual checks.

## The files

| Part | Files | Source (English) |
|---|---|---|
| Window — its dialogs and notifications, «Coming» in Settings → About, the core's shared AI steps | `packages/clipit/src/clipit/web/i18n/*.json` | `packages/clipit/src/clipit/web/i18n/en.json` |
| VodCut — its places in the window and its AI steps | `packages/vodcut/src/vodcut/web/i18n/*.json` | `packages/vodcut/src/vodcut/web/i18n/en.json` |

Each file is a flat JSON object `{"key": "text"}`. A file is named by its language code: `ru`,
`de`, `pt-BR`, `zh-Hans`. `{name}` in a text is a value ClipIt fills in; a translation keeps the same ones (a test checks).
A key a language lacks, or an empty text, is shown in English, so a language can go out half translated.

What is not here: the README and the guides for newcomers. They are written in Russian — `README.md` and
`docs/guide/*.md` are the source — and every other language, English included, is translated from them as whole files:
`README.<language>.md` and `docs/guide/<language>/`, sent as ordinary pull requests. A change to the Russian source
changes the English translation in the same pull request; the other languages follow. The Russian `README.md` lists
every language, and a test (`tests/test_docs.py`) checks that each has its README and every guide, that each says it
was translated automatically from the Russian original with a link to it, and that every link leads to a
file and heading that exist. A new language adds both, and its name to `LANGS` in `scripts/doc_languages.py`, which
writes the language line at the top of every page. The window's words below keep English as their source.

The AI's steps and a tool's own places are in the same files: a step's name, its one sentence, what it does, the step
of the tool it serves, how much it reads and why — keys `agent.<id>.title`, `.short`, `.does`, `.stage`, `.needs`,
`.why` (the core's shared steps — layout, ad banner, critic — in the window's files, a tool's own steps in the tool's);
a tool's kind of request and its page under Plugins — `request.title`, `request.about`, `tool.about` in the tool's files.
In the code (`Agent`, `RequestKind`, `Page.about`) there are only keys; a key no file has is shown as it is.

## For developers

- A new text goes to `en.json` first, under a new key, and to `ru.json` in the same pull request; other languages
  follow by pull request. Never write a text into `app.js`, `section.js`, `index.html` or a Python message: the tests
  in `packages/clipit/tests/test_i18n.py` fail on Russian or a capitalised phrase in the code, on a key the code asks for
  that `en.json` lacks, and on languages whose keys differ.
- Changing an English text that is already translated: change its key too when the meaning changes, so translators see
  it as new.
- The page loads `/static/i18n/en.json` and the chosen language at start (`app.js`, `loadWords`); a tool's words come
  from `/tools/<name>/i18n/`. Python reads the same files through `clipit.i18n.text(key, lang)`.
- «Coming» (`soon.json`) holds only what each item is; its words are keys `soon.<id>.title`, `soon.<id>.summary`,
  `soon.<id>.lead`, `soon.<id>.note`, `soon.<id>.points.1`, `.2`, … in the window's files.

## How to translate by pull request

1. Copy `en.json` of the part you translate (see the table) to `<code>.json` in the same folder, or open the existing
   file of your language.
2. Translate the text of each key; leave the keys and every `{name}` as they are. Every language keeps all the keys of
   `en.json` (a test checks); an empty text is shown in English.
3. Run `uv run pytest packages/clipit/tests/test_i18n.py -q` and open a pull request.
