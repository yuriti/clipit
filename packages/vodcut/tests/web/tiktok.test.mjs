// TikTok's content-sharing rules, each as the screen applies it. Run: node --test
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  CAPTION_LIMIT, caption, consentKey, errorKey, labelNote, needsRelink, newForm, postInfo, privacyOptions, publishBlock, sentTo, settle,
} from "../../src/vodcut/web/tiktok.js";

const creator = { privacy_level_options: ["PUBLIC_TO_EVERYONE", "SELF_ONLY"], max_video_post_duration_sec: 60 };
const form = (over = {}, mode = "direct") => ({ ...newForm(mode), creator, duration: 30, privacy: "PUBLIC_TO_EVERYONE", ...over });

test("nothing is chosen for the person: no privacy, no interaction, no disclosure", () => {
  const f = newForm("direct");
  assert.equal(f.privacy, "");
  assert.deepEqual([f.comment, f.duet, f.stitch, f.disclose, f.yourBrand, f.branded], [false, false, false, false, false, false]);
});

test("publish waits for TikTok's answer about the account and for the clip's length", () => {
  assert.equal(publishBlock(form({ creator: null })), "loading");
  assert.equal(publishBlock(form({ duration: null })), "loading");
  assert.equal(publishBlock(form()), null);
});

test("a clip longer than the account allows is blocked, also as a draft", () => {
  assert.equal(publishBlock(form({ duration: 60 })), null);
  assert.equal(publishBlock(form({ duration: 60.5 })), "too_long");
  assert.equal(publishBlock(form({ duration: 61 }, "draft")), "too_long");
});

test("no privacy chosen, or one TikTok does not offer: publish is off", () => {
  assert.equal(publishBlock(form({ privacy: "" })), "need_privacy");
  assert.equal(publishBlock(form({ privacy: "MUTUAL_FOLLOW_FRIENDS" })), "need_privacy");
});

test("a draft needs no privacy and no disclosure", () => {
  assert.equal(publishBlock(form({ privacy: "", disclose: true }, "draft")), null);
});

test("disclosure on needs «your brand», «branded content» or both", () => {
  assert.equal(publishBlock(form({ disclose: true })), "need_disclosure");
  for (const choice of [{ yourBrand: true }, { branded: true }, { yourBrand: true, branded: true }])
    assert.equal(publishBlock(form({ disclose: true, ...choice })), null);
});

test("branded content cannot be private: the option is off, an earlier choice is taken back", () => {
  const f = form({ privacy: "SELF_ONLY", disclose: true, branded: true });
  assert.equal(publishBlock(f), "branded_private");
  assert.deepEqual(privacyOptions(f).map((o) => o.disabled), [false, true]);
  assert.equal(settle(f).privacy, "");
  assert.equal(publishBlock(f), "need_privacy");
  const own = form({ privacy: "SELF_ONLY", disclose: true, yourBrand: true });
  assert.equal(settle(own).privacy, "SELF_ONLY");
  assert.deepEqual(privacyOptions(own).map((o) => o.disabled), [false, false]);
  // switched off again, a hidden «branded» tick counts for nothing
  assert.equal(publishBlock(form({ privacy: "SELF_ONLY", disclose: false, branded: true })), null);
});

test("the label TikTok will put on the post", () => {
  assert.equal(labelNote(form({ yourBrand: true })), null);
  assert.equal(labelNote(form({ disclose: true })), null);
  assert.equal(labelNote(form({ disclose: true, yourBrand: true })), "promo");
  assert.equal(labelNote(form({ disclose: true, branded: true })), "paid");
  assert.equal(labelNote(form({ disclose: true, branded: true, yourBrand: true })), "paid");
});

test("consent names the music confirmation, with branded content its policy too", () => {
  assert.equal(consentKey(form()), "tt_consent");
  assert.equal(consentKey(form({ disclose: true, yourBrand: true })), "tt_consent");
  assert.equal(consentKey(form({ disclose: true, branded: true })), "tt_consent_branded");
});

test("what is sent is what the person ticked; what the account turned off stays off", () => {
  const f = form({ title: "T", comment: true, duet: true, disclose: false, yourBrand: true, branded: true,
    creator: { ...creator, duet_disabled: true } });
  assert.deepEqual(postInfo(f), { title: "T", privacy_level: "PUBLIC_TO_EVERYONE", disable_comment: false, disable_duet: true,
    disable_stitch: true, brand_content_toggle: false, brand_organic_toggle: false });
  assert.equal(settle(f).duet, false);
  const brand = postInfo(form({ disclose: true, branded: true, yourBrand: true }));
  assert.deepEqual([brand.brand_content_toggle, brand.brand_organic_toggle], [true, true]);
});

test("the caption is the title and the keywords as hashtags, nothing added", () => {
  assert.equal(caption("A title", ["big win", "csgo", "csgo", "!!", "\u043d\u0438\u043a"]), "A title #bigwin #csgo #\u043d\u0438\u043a");
  assert.equal(caption("Only"), "Only");
  assert.equal(caption("x".repeat(3000)).length, CAPTION_LIMIT);
});

test("every error has words in both languages", () => {
  const en = JSON.parse(readFileSync(new URL("../../src/vodcut/web/i18n/en.json", import.meta.url)));
  const ru = JSON.parse(readFileSync(new URL("../../src/vodcut/web/i18n/ru.json", import.meta.url)));
  const codes = ["not_signed_in", "tiktok_disabled", "reauth_required", "spam_risk_too_many_posts", "spam_risk_user_banned_from_posting",
    "reached_active_user_cap", "unaudited_client_can_only_post_to_private_accounts", "privacy_level_option_mismatch", "rate_limit_exceeded",
    "scope_not_authorized", "file_format_check_failed", "duration_check_failed", "video_pull_failed", "upload_http_500",
    "spam_risk_too_many_pending_share", "unreachable", "token_unreadable", undefined];
  for (const code of codes) {
    const key = errorKey(code);
    assert.notEqual(key, "tt_err_generic", String(code));
    assert.ok(en[key] && ru[key], key);
  }
  assert.equal(errorKey("something_new"), "tt_err_generic");
  assert.ok(en.tt_err_generic.includes("{code}"));
  assert.ok(needsRelink("reauth_required") && needsRelink("scope_not_authorized") && needsRelink("token_unreadable") && !needsRelink("upload"));
});

test("a clip is marked as sent unless TikTok refused it", () => {
  assert.deepEqual(sentTo([{ display_name: "a", status: "failed" }]), []);
  assert.deepEqual(sentTo([{ display_name: "a", status: "processing" }, { display_name: "a", status: "PUBLISH_COMPLETE" }]), ["a"]);
  assert.deepEqual(sentTo(undefined), []);
});
