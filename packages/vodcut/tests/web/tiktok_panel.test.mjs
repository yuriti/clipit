// The panel when the answers stop coming: it says so, and never marks a clip as sent without knowing. Run: node --test
import { test } from "node:test";
import assert from "node:assert/strict";
import { install } from "../../../clipit/tests/web/fakedom.mjs";

install();
const dom = await import("../../../clipit/src/clipit/web/dom.js");
const { POLL_MISSES, canPublish, publishPanel } = await import("../../src/vodcut/web/tiktok.js");

let timers = [];
globalThis.setTimeout = (fn) => { timers.push(fn); return timers.length; };
globalThis.clearTimeout = () => {};
const settle = async () => { for (let i = 0; i < 20; i++) await Promise.resolve(); };
// each timer in turn, as the clock would; gives up after `most` so an endless retry fails the test
async function run(most = 20) {
  await settle();
  let n = 0;
  while (timers.length && n < most) { timers.shift()(); n++; await settle(); }
  return n;
}
const fail = (code, status) => { throw Object.assign(new Error(code), { code, status }); };

const ready = { enabled: true, audited: false, signed_in: true, accounts: [{ id: "a1", display_name: "N" }], link: null };
let nth = 0;
function open({ state = () => ready, task }) {
  timers = [];
  const sent = [];
  const api = {
    ...dom, tool: { name: "vodcut" }, t: (k) => k, toast() {}, copy() {}, openSettings() {},
    getJSON: async (url) => (url === "/api/tiktok" ? state() : task()),
    postJSON: async (url) => (url.endsWith("/creator") ? { creator_nickname: "N" } : url.endsWith("/publish") ? { task: "t1", mode: "draft" } : state()),
  };
  const panel = publishPanel(api, { job: "j" + ++nth, clip: "c1", file: "clips/c1.mp4", title: "T", keywords: [],
    video: { duration: 8, addEventListener() {}, removeEventListener() {} }, onClose() {}, onSent: () => sent.push(1), onLeave() {} });
  const said = () => panel.el.textContent;
  const send = async () => { await settle(); panel.el.querySelector(".vc-tt-go").click(); };
  return { panel, sent, said, send };
}

test("an upload nobody remembers is not marked as sent", async () => {
  const p = open({ task: () => fail("not_found", 404) });
  await p.send();
  await run();
  assert.match(p.said(), /tt_err_status_unclear/);
  assert.equal(p.sent.length, 0);
});

test("questions with no answer end in words and «try again», which asks again", async () => {
  let asked = 0, works = false;
  const p = open({ task: () => { asked++; return works ? { state: "done", error: "" } : fail("offline"); } });
  await p.send();
  assert.equal(await run(), POLL_MISSES - 1);
  assert.equal(asked, POLL_MISSES);
  assert.match(p.said(), /tt_lost_track.*tt_err_network.*tt_retry/);
  assert.equal(p.sent.length, 0);
  works = true;
  p.panel.el.querySelectorAll("button").find((b) => b.textContent === "tt_retry").click();
  await run();
  assert.match(p.said(), /tt_sent_draft/);
  assert.equal(p.sent.length, 1);
});

test("a sign-in that cannot be followed says so instead of waiting for ever", async () => {
  let asked = 0;
  const p = open({ state: () => (asked++ ? fail("offline") : { ...ready, link: { state: "waiting", url: "" } }) });
  assert.equal(await run(), POLL_MISSES);
  assert.match(p.said(), /tt_err_network.*tt_retry/);
});

test("a note that could not be written is said", async () => {
  const p = open({ task: () => ({ state: "done", error: "", unrecorded: true }) });
  await p.send();
  await run();
  assert.match(p.said(), /tt_not_recorded/);
});

test("in Docker there is no button to link an account, only where to do it", async () => {
  for (const accounts of [[], ready.accounts]) {
    const p = open({ state: () => ({ ...ready, accounts, in_docker: true }) });
    await settle();
    assert.match(p.said(), /tt_in_docker/);
    assert.doesNotMatch(p.said(), /tt_link/);
  }
});


test("the viewer offers publishing without asking our server", async () => {
  for (const [answer, shown] of [[() => ({ clips: {} }), true], [() => fail("internal", 500), true], [() => fail("not_found", 404), false]]) {
    const asked = [];
    assert.equal(await canPublish(async (url) => { asked.push(url); return answer(); }, "vodcut", "a b"), shown);
    assert.deepEqual(asked, ["/api/tiktok/jobs/vodcut/a%20b"]);     // this computer's record, never /api/tiktok
  }
});

test("signed out, the panel says to sign in first", async () => {
  const p = open({ state: () => ({ ...ready, signed_in: false, accounts: [] }) });
  await settle();
  assert.match(p.said(), /tt_err_not_signed_in.*tt_sign_in/);
});
