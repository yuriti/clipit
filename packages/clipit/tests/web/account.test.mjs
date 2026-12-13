// How the account area words the sign-in method. Run: node --test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { signInLabel, signedInWith } from "../../src/clipit/web/account.js";

const words = (lang) => JSON.parse(readFileSync(new URL(`../../src/clipit/web/i18n/${lang}.json`, import.meta.url), "utf8"));
const translator = (lang) => { const w = words(lang); return (key, vars = {}) => (w[key] ?? key).replace(/\{(\w+)\}/g, (m, k) => vars[k] ?? m); };

test("each sign-in method is named with the display name, in both languages", () => {
  for (const [provider, label] of [["google", "Google"], ["twitch", "Twitch"], ["telegram", "Telegram"], ["tiktok", "TikTok"]]) {
    assert.equal(signInLabel({ provider, name: "Anna" }, translator("en")), `Signed in with ${label} · Anna`);
    assert.equal(signInLabel({ provider, name: "Anna" }, translator("ru")), `Вы вошли через ${label} · Anna`);
  }
});

test("an unknown provider leaves just the name; nothing missing is ever shown as a key", () => {
  const t = translator("en");
  assert.equal(signInLabel({ provider: "myspace", name: "Anna" }, t), "Anna");
  assert.equal(signInLabel({ name: "Anna" }, t), "Anna");
  assert.equal(signedInWith({ provider: "myspace" }, t), "");
  assert.equal(signInLabel({ provider: "google" }, t), "Signed in with Google");
  assert.equal(signInLabel({}, t), "Account");
  assert.equal(signInLabel(null, t), "Account");
});
