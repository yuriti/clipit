// «Publish to TikTok» in the clip viewer. The screen follows TikTok's content-sharing guidelines: its rules are the
// pure functions here (tests/web/tiktok.test.mjs), the panel below only draws them. Until TikTok has approved the app
// («audited»), a clip can only go to the person's TikTok inbox as a draft.

export const MUSIC_URL = "https://www.tiktok.com/legal/page/global/music-usage-confirmation/en";
export const BRANDED_URL = "https://www.tiktok.com/legal/page/global/bc-policy/en";
export const CAPTION_LIMIT = 2200;
export const POLL_MISSES = 4;      // this many questions in a row with no answer: say so and offer to ask again
export const INTERACTIONS = ["comment", "duet", "stitch"];

export const newForm = (mode) => ({ mode, creator: null, duration: null, title: "", privacy: "", comment: false, duet: false,
  stitch: false, disclose: false, yourBrand: false, branded: false });

const brandedOn = (f) => f.disclose && f.branded;

// why «Publish» is off, or null when it may be pressed
export function publishBlock(f) {
  if (!f.creator || !(f.duration > 0)) return "loading";
  const max = f.creator.max_video_post_duration_sec;
  if (max > 0 && f.duration > max) return "too_long";
  if (f.mode !== "direct") return null;        // a draft: privacy and the rest are chosen in TikTok itself
  if (!(f.creator.privacy_level_options || []).includes(f.privacy)) return "need_privacy";
  if (f.disclose && !f.yourBrand && !f.branded) return "need_disclosure";
  if (brandedOn(f) && f.privacy === "SELF_ONLY") return "branded_private";
  return null;
}

export const privacyOptions = (f) => (f.creator?.privacy_level_options || []).map((value) => ({ value, disabled: value === "SELF_ONLY" && brandedOn(f) }));

// branded content cannot be private: a private choice made before is taken back, never swapped for another
export function settle(f) {
  if (brandedOn(f) && f.privacy === "SELF_ONLY") f.privacy = "";
  for (const k of INTERACTIONS) if (f.creator?.[k + "_disabled"]) f[k] = false;
  return f;
}

// TikTok's label on the post: «Paid partnership» for branded content (also with «your brand»), else «Promotional content»
export const labelNote = (f) => (!f.disclose ? null : f.branded ? "paid" : f.yourBrand ? "promo" : null);

export const consentKey = (f) => (f.mode === "direct" && brandedOn(f) ? "tt_consent_branded" : "tt_consent");

export function postInfo(f) {
  const off = (k) => !!f.creator?.[k + "_disabled"] || !f[k];
  return { title: f.title, privacy_level: f.privacy, disable_comment: off("comment"), disable_duet: off("duet"),
    disable_stitch: off("stitch"), brand_content_toggle: brandedOn(f), brand_organic_toggle: f.disclose && f.yourBrand };
}

// the clip's title and its keywords as hashtags; nothing of ours is added
export function caption(title, keywords = []) {
  const tags = [...new Set(keywords.map((k) => String(k).replace(/[^\p{L}\p{M}\p{N}_]+/gu, "")).filter(Boolean))].map((k) => "#" + k);
  return [String(title || "").trim(), tags.join(" ")].filter(Boolean).join(" ").slice(0, CAPTION_LIMIT);
}

const ERRORS = new Set(["not_signed_in", "tiktok_disabled", "reauth_required", "spam_risk_too_many_posts", "spam_risk_user_banned_from_posting",
  "reached_active_user_cap", "unaudited_client_can_only_post_to_private_accounts", "privacy_level_option_mismatch", "rate_limit_exceeded",
  "scope_not_authorized", "file_format_check_failed", "duration_check_failed", "frame_rate_check_failed", "picture_size_check_failed",
  "drafts_limit", "upload", "network", "status_unknown", "login_timeout", "access_denied", "cancelled", "port_busy", "not_from_phone", "branded_private", "token_unreadable"]);
const SAME = { access_token_invalid: "reauth_required", spam_risk_too_many_pending_share: "drafts_limit", video_pull_failed: "upload",
  file_changed: "upload", unreachable: "network", offline: "network", server_unavailable: "network", not_ours: "network", invalid_response: "network",
  bad_file: "file_format_check_failed" };

export function errorKey(code) {
  const c = !code ? "network" : String(code).startsWith("upload_") ? "upload" : SAME[code] || code;
  return ERRORS.has(c) ? "tt_err_" + c : "tt_err_generic";
}
export const needsRelink = (code) => ["reauth_required", "scope_not_authorized", "access_token_invalid", "token_unreadable"].includes(code);

// who a clip has gone to (a refused upload does not count)
export const sentTo = (rows) => [...new Set((rows || []).filter((r) => r.status !== "failed").map((r) => r.display_name || "TikTok"))];

// Whether the viewer shows «Publish to TikTok»: only a window without the routes has no button (signed out and Docker
// show it too: the panel says what is needed). Asks for the request's own record, kept on this computer: our server is
// asked only once the panel opens.
export const canPublish = (getJSON, tool, job) =>
  getJSON(`/api/tiktok/jobs/${tool}/${encodeURIComponent(job)}`).then(() => true, (e) => e.status !== 404);

const running = new Map();   // job/clip → the upload on its way: the panel opened again follows it

// The panel in the viewer's right side; the clip itself keeps playing on the left.
export function publishPanel(api, { job, clip, file, title, keywords, video, fallbackDuration, onClose, onSent, onLeave }) {
  const { t, h, getJSON, postJSON, toast, copy } = api;
  const tool = api.tool.name;
  const key = job + "/" + clip;
  const el = h("div.vc-tt");
  const head = h("div.vc-tt-head", h("h2", t("tt_title")), h("button.btn.btn-ghost.btn-sm", { type: "button", onclick: () => onClose() }, t("tt_back")));
  const body = h("div.vc-tt-body", { "aria-live": "polite" });
  el.append(head, body);

  let state = null, account = null, form = newForm("draft"), closed = false, timer = null, asked = 0, linkMisses = 0, sync = () => {};
  const later = (ms, fn) => { clearTimeout(timer); timer = setTimeout(() => { if (!closed) fn(); }, ms); };
  const duration = () => (video.duration > 0 && Number.isFinite(video.duration) ? video.duration : fallbackDuration > 0 ? fallbackDuration : null);
  const onMeta = () => { form.duration = duration(); sync(); };
  video.addEventListener("loadedmetadata", onMeta);

  const button = (label, fn, cls = "btn.btn-sm") => h("button." + cls, { type: "button", onclick: fn }, label);
  const note = (kind, ...kids) => h("div.result." + kind, h("span", ...kids));
  const errorText = (code) => t(errorKey(code), { code: code || "" });
  const signIn = () => button(t("tt_sign_in"), () => { onLeave(); api.openSettings("account"); });
  const failure = (code, retry) => {
    const actions = [];
    if (needsRelink(code)) actions.push(state?.in_docker ? note("warn", t("tt_in_docker")) : button(t("tt_relink"), link));
    else if (code === "not_signed_in") actions.push(signIn());
    else if (retry) actions.push(button(t("tt_retry"), retry));
    return h("div.vc-tt-fail", note("bad", errorText(code)), ...actions);
  };

  async function load() {
    try { state = await getJSON("/api/tiktok"); }
    catch (e) { if (!closed) body.replaceChildren(failure(e.code, load)); return; }
    if (closed) return;
    const going = running.get(key);
    if (going) return follow(going);
    draw();
  }

  async function link() {
    try { state = await postJSON("/api/tiktok/link"); }
    catch (e) { if (!closed) toast(errorText(e.code), "bad"); return; }
    if (!closed) { account = null; draw(); }
  }

  const linkWaiting = () => state.link?.state === "waiting";
  function draw() {
    sync = () => {};
    if (!state.signed_in) return body.replaceChildren(note("warn", t("tt_err_not_signed_in")), signIn());
    if (!state.enabled) return body.replaceChildren(note("warn", t("tt_err_tiktok_disabled")));
    const parts = [];
    if (linkWaiting()) {
      parts.push(h("p.faint", t("tt_linking"), " ", state.link.url ? h("a", { href: state.link.url, target: "_blank", rel: "noopener noreferrer" }, t("tt_open_again")) : null),
        button(t("tt_relink_again"), link));
      later(2000, async () => {
        try { state = await getJSON("/api/tiktok"); linkMisses = 0; }
        catch (e) {
          if (closed) return;
          if (++linkMisses >= POLL_MISSES) { linkMisses = 0; return body.replaceChildren(failure(e.code, load)); }
        }
        if (!closed) draw();
      });
      return body.replaceChildren(...parts);
    }
    if (state.link?.state === "failed" && state.link.error !== "cancelled") parts.push(note("bad", errorText(state.link.error)));
    if (!state.accounts.length) return body.replaceChildren(...parts, ...(state.in_docker ? [note("warn", t("tt_in_docker"))]
      : [h("p", t("tt_no_accounts")), button(t("tt_link"), link, "btn.btn-primary")]));
    if (!state.accounts.some((a) => a.id === account)) account = state.accounts.length === 1 ? state.accounts[0].id : null;
    // one account for each post, chosen by the person: there is no «all»
    const picker = h("div.vc-tt-accounts", { role: "radiogroup", "aria-label": t("tt_account") }, state.accounts.map((a) => {
      const b = h("button.vc-tt-account", { type: "button", role: "radio", "aria-checked": String(a.id === account), onclick: () => {
        account = a.id;
        for (const x of picker.children) x.setAttribute("aria-checked", String(x === b));
        creator();
      } }, avatar(a.avatar_url), h("span", a.display_name || "TikTok"), a.needs_reauth ? h("span.chip.warn", t("tt_needs_relink")) : null);
      return b;
    }));
    const area = h("div.vc-tt-area");
    body.replaceChildren(...parts, h("div.vc-tt-label", t("tt_account")), picker,
      state.in_docker ? h("p.faint", t("tt_in_docker")) : button(t("tt_link_more"), link, "btn.btn-ghost.btn-sm"), area);
    creator();
  }

  const avatar = (url) => (url ? h("img.vc-tt-avatar", { src: url, alt: "" }) : h("span.vc-tt-avatar"));

  // asked each time the screen opens and on each change of account, as TikTok requires
  async function creator() {
    const area = body.querySelector(".vc-tt-area");
    if (!area) return;
    const ticket = ++asked;
    sync = () => {};
    const typed = form.title;
    form = newForm(state.audited ? "direct" : "draft");
    form.title = typed || caption(title, keywords);
    if (!account) return area.replaceChildren(h("p.faint", t("tt_choose_account")));
    if (state.accounts.find((a) => a.id === account)?.needs_reauth) return area.replaceChildren(failure("reauth_required"));
    area.replaceChildren(h("p.faint", t("tt_checking")));
    let info;
    try { info = await postJSON("/api/tiktok/creator", { account }); }
    catch (e) { if (!closed && ticket === asked) area.replaceChildren(failure(e.code, creator)); return; }
    if (closed || ticket !== asked) return;
    form.creator = info;
    form.duration = duration();
    drawForm(area);
  }

  function check(label, onChange, hint) {
    const input = h("input", { type: "checkbox" });
    input.onchange = () => { onChange(input.checked); sync(); };
    const row = h("label.vc-tt-check", input, h("span", label), hint ? h("small", hint) : null);
    return { row, input };
  }

  function drawForm(area) {
    const direct = form.mode === "direct", info = form.creator;
    const name = info.creator_nickname || info.creator_username || "";
    const text = h("textarea.vc-tt-caption", { rows: "4", maxlength: String(CAPTION_LIMIT), "aria-label": t("tt_caption") });
    text.value = form.title;
    text.oninput = () => { form.title = text.value; };
    const kids = [h("p.vc-tt-to", avatar(info.creator_avatar_url), h("span", t(direct ? "tt_posting_to" : "tt_drafting_to", { name })))];
    if (!direct) kids.push(h("p.vc-tt-note", t("tt_draft_note")));
    const captionHead = h("div.vc-tt-label", t("tt_caption"), direct ? null : button(t("tt_copy_caption"), (e) => copy(form.title, e.currentTarget)));
    kids.push(captionHead, text);

    let select = null, boxes = [], brandBox = null, labelText = null, privacyHint = null;
    if (direct) {
      select = h("select.select", { "aria-label": t("tt_privacy") });
      select.onchange = () => { form.privacy = select.value; sync(); };
      select.append(h("option", { value: "", disabled: true }, t("tt_privacy_choose")),
        ...(info.privacy_level_options || []).map((v) => h("option", { value: v }, t("tt_privacy_" + v) === "tt_privacy_" + v ? v : t("tt_privacy_" + v))));
      privacyHint = h("p.hint.vc-tt-privacy-hint", t("tt_branded_private"));
      boxes = INTERACTIONS.map((k) => {
        const off = !!info[k + "_disabled"];
        const c = check(t("tt_allow_" + k), (v) => { form[k] = v; }, off ? t("tt_off_in_tiktok") : null);
        c.input.disabled = off;
        if (off) { c.row.classList.add("off"); c.row.setAttribute("title", t("tt_off_in_tiktok")); }
        return c.row;
      });
      const disclose = h("input", { type: "checkbox", role: "switch", "aria-label": t("tt_disclose") });
      disclose.onchange = () => { form.disclose = disclose.checked; sync(); };
      brandBox = h("div.vc-tt-brand", check(t("tt_your_brand"), (v) => { form.yourBrand = v; }, t("tt_your_brand_hint")).row,
        check(t("tt_branded"), (v) => { form.branded = v; }, t("tt_branded_hint")).row);
      labelText = h("p.vc-tt-note.vc-tt-labelled");
      kids.push(h("div.vc-tt-label", t("tt_privacy")), select, privacyHint,
        h("div.vc-tt-label", t("tt_interactions")), h("div.vc-tt-checks", boxes),
        h("div.vc-tt-switch", h("div", h("b", t("tt_disclose")), h("p.hint", t("tt_disclose_hint"))), h("label.switch", disclose, h("span"))),
        brandBox, labelText);
    }

    const consent = h("p.vc-tt-consent");
    const why = h("p.hint.vc-tt-why");
    const go = button(t(direct ? "tt_publish" : "tt_send_draft"), () => send(), "btn.btn-primary");
    go.classList.add("vc-tt-go");
    const wrap = h("span.vc-tt-gowrap", go);      // a disabled button shows no hover text: its wrapper does
    kids.push(consent, wrap, why);
    area.replaceChildren(...kids);

    let consentShown = null;
    sync = () => {
      settle(form);
      const block = publishBlock(form);
      go.disabled = block !== null;
      const reason = block === null ? "" : t("tt_block_" + block, { max: Math.floor(info.max_video_post_duration_sec || 0) });
      wrap.setAttribute("title", reason);
      why.textContent = reason;
      if (direct) {
        const options = privacyOptions(form);
        for (const o of select.querySelectorAll("option")) {
          const found = options.find((x) => x.value === o.getAttribute("value"));
          if (!found) continue;
          o.disabled = found.disabled;
          o.setAttribute("title", found.disabled ? t("tt_branded_private") : "");
        }
        select.value = form.privacy;
        privacyHint.hidden = !options.some((o) => o.disabled);
        brandBox.hidden = !form.disclose;
        const label = labelNote(form);
        labelText.hidden = !label;
        labelText.textContent = label ? t("tt_label_" + label) : "";
      }
      const wanted = consentKey(form);
      if (wanted !== consentShown) { consentShown = wanted; consent.replaceChildren(...consentLine(wanted)); }
    };
    sync();

    async function send() {
      if (publishBlock(form) !== null) return;
      go.disabled = true;
      let answer;
      try {
        answer = await postJSON("/api/tiktok/publish", { account, tool, job, clip, file, mode: form.mode,
          ...(form.mode === "direct" ? { post_info: postInfo(form) } : {}) });
      } catch (e) {
        if (closed) return;
        sync();
        why.textContent = errorText(e.code);
        toast(why.textContent, "bad");
        return;
      }
      const going = { task: answer.task, mode: answer.mode, name, title: form.title };
      running.set(key, going);
      if (!closed) follow(going);
    }
  }

  function consentLine(wanted) {
    const link = (url, label) => h("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, label);
    return t(wanted, { music: "{music}", branded: "{branded}" }).split(/(\{music\}|\{branded\})/).filter(Boolean).map((part) =>
      part === "{music}" ? link(MUSIC_URL, t("tt_music_link")) : part === "{branded}" ? link(BRANDED_URL, t("tt_branded_link")) : part);
  }

  // upload → TikTok's processing → how it ended
  function follow(going) {
    sync = () => {};
    const line = h("p.vc-tt-status"), bar = h("i"), box = h("div.bar", bar), end = h("div.vc-tt-end");
    const draft = going.mode === "draft";
    body.replaceChildren(line, box, end);
    let misses = 0, unrecorded = false;
    const finish = (...kids) => {
      running.delete(key);
      box.hidden = true;
      end.replaceChildren(...kids, ...(unrecorded ? [note("warn", t("tt_not_recorded"))] : []), ...(draft ? [button(t("tt_copy_caption"), (e) => copy(going.title, e.currentTarget))] : []),
        button(t("tt_done"), () => onClose(), "btn.btn-primary.btn-sm"));
    };
    const ask = async () => {
      let task;
      try { task = await getJSON("/api/tiktok/publish/" + encodeURIComponent(going.task)); }
      catch (e) {
        if (closed) return;
        if (e.status === 404) {         // Clip It! started again meanwhile: nobody knows, so no «sent» mark
          line.textContent = t("tt_err_status_unclear");
          return finish();
        }
        if (++misses < POLL_MISSES) return later(3000, ask);
        line.textContent = t("tt_lost_track");
        box.hidden = true;
        return end.replaceChildren(failure(e.code, () => follow(going)));
      }
      if (closed) return;
      misses = 0;
      unrecorded = !!task.unrecorded;
      if (task.state === "uploading") {
        const percent = Math.round((task.progress || 0) * 100);
        line.textContent = t("tt_uploading", { p: percent });
        bar.style.width = percent + "%";
        return later(700, ask);
      }
      if (task.state === "processing") {
        line.textContent = t("tt_processing");
        box.hidden = true;
        return later(3000, ask);
      }
      if (task.state === "failed") {
        line.textContent = t("tt_failed");
        return finish(failure(task.error));
      }
      onSent();
      if (task.error) { line.textContent = t("tt_err_status_unknown"); return finish(); }
      line.textContent = t(draft ? "tt_sent_draft" : "tt_published", { name: going.name });
      finish();
    };
    line.textContent = t("tt_uploading", { p: 0 });
    ask();
  }

  body.replaceChildren(h("p.faint", t("tt_checking")));
  load();
  return {
    el,
    close: () => { closed = true; clearTimeout(timer); video.removeEventListener("loadedmetadata", onMeta); el.remove(); },
  };
}
