// The Deprecify dashboard. Plain JavaScript with no build step and no dependencies.
// Every value from the scan reaches the page as text (textContent), never as HTML.

import { models } from "./models.js";

const TOKEN = "deprecify-token";
const BUCKETS = ["overdue", "within 30 days", "within 90 days", "later", "no date set"];
const CLASS = {
  overdue: "overdue", "within 30 days": "d30", "within 90 days": "d90",
  later: "later", "no date set": "nodate",
};
const KIND = {
  shutdown: "shutdown", removal: "removed", "end-of-support": "end of support",
  deprecation: "deprecated",
};
const view = document.getElementById("view");
let data = null; // the latest /api/report
let polling = null;

export class NeedToken extends Error {}

// ---- Small helpers ---------------------------------------------------------------

export function h(tag, attrs, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (value === null || value === undefined || value === false) continue;
    if (key === "class") el.className = value;
    else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else el.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat()) {
    if (child === null || child === undefined || child === false) continue;
    el.append(child instanceof Node ? child : String(child));
  }
  return el;
}

// Links only ever go to the provider's https pages, and never say where they came from.
function link(url, text) {
  if (typeof url !== "string" || !url.startsWith("https://")) return document.createTextNode(text);
  return h("a", { href: url, rel: "noopener noreferrer", target: "_blank" }, text);
}

export const plural = (n, word) => `${n} ${word}${n === 1 ? "" : "s"}`;
const badge = (bucket) =>
  bucket ? h("span", { class: `badge ${CLASS[bucket]}` }, bucket) : h("span", { class: "badge none" }, "no deadline");

export function day(iso) {
  const d = new Date(`${iso}T00:00:00Z`);
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric", timeZone: "UTC" });
}

function deadline(finding) {
  const kind = KIND[finding.kind] || finding.kind;
  if (!finding.sunset) return `${kind}, no date set`;
  const n = finding.days_left;
  const rel = n > 0 ? `in ${plural(n, "day")}` : n === 0 ? "today" : `${plural(-n, "day")} ago`;
  return `${kind} ${day(finding.sunset)} (${rel})`;
}

function apiHref(row) {
  return `#/api/${encodeURIComponent(row.id)}`;
}

// ---- Talking to the server -------------------------------------------------------

function takeToken() {
  const match = location.hash.match(/token=([\w-]+)/);
  if (match) {
    sessionStorage.setItem(TOKEN, match[1]);
    history.replaceState(null, "", `${location.pathname}#/`);
  }
}

export async function api(path, options = {}) {
  const headers = { ...(options.headers || {}), Authorization: `Bearer ${sessionStorage.getItem(TOKEN) || ""}` };
  const response = await fetch(path, { ...options, headers, cache: "no-store" });
  if (response.status === 401) throw new NeedToken();
  return response;
}

async function load() {
  clearTimeout(polling);
  try {
    const response = await api("/api/report");
    const body = await response.json();
    const status = response.status === 200 ? body.status : body;
    showStatus(status);
    if (status.state === "scanning") polling = setTimeout(load, 700);
    if (response.status === 200) {
      // Draw again only when a scan has finished, so a rescan doesn't reset the page.
      if (!data || data.status.finished !== status.finished) {
        data = body;
        route();
      }
    } else if (response.status === 202) {
      if (!data) render(h("p", { class: "empty" }, `Scanning ${status.root}…`));
    } else {
      render(h("div", { class: "empty" }, h("p", { class: "error" }, "The scan failed: ", status.error || "unknown error")));
    }
  } catch (error) {
    if (error instanceof NeedToken) return login();
    render(h("p", { class: "empty error" }, "Can't reach the dashboard server. Is `deprecify ui` still running?"));
  }
}

function showStatus(status) {
  const text = document.getElementById("status");
  const button = document.getElementById("rescan");
  button.disabled = status.state === "scanning";
  text.title = status.error || "";
  if (status.state === "scanning") text.textContent = "Scanning…";
  else if (status.state === "failed") text.textContent = "Last scan failed";
  else if (status.finished) text.textContent = `Scanned at ${new Date(status.finished * 1000).toLocaleTimeString()}`;
}

async function rescan(exclude) {
  try {
    const body = exclude === undefined ? {} : { exclude };
    const response = await api("/api/rescan", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
    });
    showStatus(await response.json());
    polling = setTimeout(load, 500);
  } catch (error) {
    if (error instanceof NeedToken) login();
  }
}

// ---- Pages -----------------------------------------------------------------------

export function render(...nodes) {
  view.replaceChildren(...nodes.flat(Infinity).filter((n) => n !== null && n !== undefined && n !== false));
}

export function login() {
  const input = h("input", { type: "password", id: "token", autocomplete: "current-password", required: true });
  const form = h(
    "form", { class: "empty", onsubmit: (event) => {
      event.preventDefault();
      sessionStorage.setItem(TOKEN, input.value.trim());
      load();
    } },
    h("h1", {}, "Sign in"),
    h("p", { class: "sub" }, "Open the link printed in the terminal where you ran ",
      h("code", {}, "deprecify ui"), ", or enter its access token or password."),
    h("label", { for: "token" }, "Token or password"), input,
    h("div", { class: "row" }, h("button", { class: "primary", type: "submit" }, "Open the dashboard")),
  );
  render(form);
  input.focus();
}

const SHOWN_BLOCKS = 7;

// This project as a tower: a block for each deadline, the most urgent on top, then one for each
// API that has none. Each block opens the page about it.
function towerOf(apis, findings) {
  const due = findings.map((f) => {
    const row = apis.find((r) => r.findings.includes(f.id)); // none for a model ID on its own
    return { name: f.provider, href: row ? apiHref(row) : "#/deadlines", bucket: f.bucket,
      when: f.sunset ? day(f.sunset) : "", title: f.title };
  });
  const fine = apis.filter((row) => !row.findings.length)
    .map((row) => ({ name: row.provider, href: apiHref(row), bucket: null, when: "", title: "no deadline" }));
  const all = [...due, ...fine];
  const rank = (item) => (item.bucket ? BUCKETS.indexOf(item.bucket) : BUCKETS.length);
  const shown = all.sort((a, b) => rank(a) - rank(b)).slice(0, SHOWN_BLOCKS);
  const blocks = shown.map(({ name, href, bucket, when, title }, i) => {
    const block = h("a", {
      class: `block ${bucket ? CLASS[bucket] : "none"}`, href, title,
      "aria-label": `${name}: ${title}`,
    }, h("i", { class: "front" }, name, h("small", {}, when)), h("i", { class: "side" }), h("i", { class: "top" }));
    const y = (i - (shown.length - 1) / 2) * 45;
    const turn = i % 2 ? 3 : -3;
    const place = (out) => { block.style.transform = `translate3d(0, ${y}px, ${out}px) rotateY(${turn}deg)`; };
    place(0);
    block.style.animationDelay = `${(shown.length - i) * 70}ms`;
    block.addEventListener("pointerenter", () => place(34));
    block.addEventListener("pointerleave", () => place(0));
    block.addEventListener("focus", () => place(34));
    block.addEventListener("blur", () => place(0));
    return block;
  });
  const tower = h("div", { class: "tower" }, blocks);
  const stage = h("div", { class: "stage" }, tower);
  stage.addEventListener("pointermove", (event) => {
    if (event.pointerType !== "mouse" || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const box = stage.getBoundingClientRect();
    const x = (event.clientX - box.left) / box.width - 0.5;
    const y = (event.clientY - box.top) / box.height - 0.5;
    tower.style.transform = `rotateX(${-22 + y * 14}deg) rotateY(${-32 + x * 34}deg)`;
  });
  stage.addEventListener("pointerleave", () => { tower.style.transform = ""; });
  return stage;
}

function headline(summary, files, unread) {
  if (!files) return "No code here to check";  // not "nothing is retired": nothing was read
  const overdue = summary.overdue || 0;
  const soon = (summary["within 30 days"] || 0) + (summary["within 90 days"] || 0);
  const rest = (summary.later || 0) + (summary["no date set"] || 0);
  if (overdue) return `${plural(overdue, "deprecation")} past ${overdue === 1 ? "its" : "their"} sunset`;
  if (soon) return `${plural(soon, "deprecation")} due within 90 days`;
  if (rest) return "Nothing is due in the next 90 days";
  return unread ? "Nothing retired in the files that could be read" : "Nothing here is being retired";
}

function nextDeadline(findings) {
  const [next] = findings.filter((f) => f.sunset && f.days_left > 0).sort((a, b) => a.days_left - b.days_left);
  return next ? h("p", { class: "next" }, "Next deadline", h("b", {}, next.title), deadline(next)) : null;
}

function overview() {
  const { check, scan, apis } = data;
  const languages = Object.entries(scan.languages).map(([lang, n]) => `${n} ${lang}`).join(", ");
  const tiles = BUCKETS.map((name) =>
    h("div", { class: `tile ${CLASS[name]}${check.summary[name] ? "" : " zero"}` },
      h("i", { class: "gem", "aria-hidden": "true" }), h("b", {}, check.summary[name] || 0), h("span", {}, name)));
  const rows = apis.map((row) => h("tr", {},
    h("td", {}, h("a", { href: apiHref(row) }, row.provider), h("div", { class: "muted mono" }, row.package)),
    h("td", {}, row.language),
    h("td", { class: "mono" }, row.version || row.declared || "–"),
    h("td", { class: "num" }, row.places),
    h("td", { class: "num" }, row.files),
    h("td", {}, badge(row.worst), row.findings.length > 1 ? h("span", { class: "muted" }, ` +${row.findings.length - 1} more`) : null),
  ));
  const shown = new Set(apis.flatMap((row) => row.findings));
  const other = check.findings.filter((f) => !shown.has(f.id));
  return [
    h("section", { class: "sky", "aria-label": "Summary" },
      h("div", {},
        h("h1", {}, headline(check.summary, scan.files_scanned, scan.errors.length)),
        h("p", { class: "sub" }, h("b", { title: scan.root }, scan.root.split(/[\\/]/).filter(Boolean).pop() || scan.root),
          ` · ${plural(scan.files_scanned, "file")}${languages ? ` (${languages})` : ""} · as of ${day(check.as_of)}`,
          h("br"), `Checked against ${plural(check.deprecations_checked, "known deprecation")}`),
        nextDeadline(check.findings)),
      apis.length || check.findings.length ? [h("span", { class: "sun", "aria-hidden": "true" }), towerOf(apis, check.findings)] : null),
    h("section", { class: "tiles", "aria-label": "Deprecations by deadline" }, tiles),
    h("h2", {}, `APIs by risk (${apis.length})`),
    apis.length
      ? h("div", { class: "panel" }, h("table", {},
          h("thead", {}, h("tr", {}, h("th", {}, "API"), h("th", {}, "Language"), h("th", {}, "Version"),
            h("th", { class: "num" }, "Places"), h("th", { class: "num" }, "Files"), h("th", {}, "Most urgent"))),
          h("tbody", {}, rows)))
      : h("p", { class: "empty" }, "No known API SDKs or endpoints in this folder."),
    other.length ? [h("h2", {}, "Also found"), ...other.map((f) => findingCard(f))] : null,
    scan.errors.length ? [h("h2", {}, `${plural(scan.errors.length, "file")} could not be read`),
      h("ul", {}, scan.errors.slice(0, 50).map((e) => h("li", { class: "mono" }, e)))] : null,
  ];
}

const SHOWN_SITES = 10;

function findingCard(finding, withSites = true) {
  const pins = Object.entries(finding.pinned).map(([, p]) =>
    h("p", {}, `Your version: ${p.package} ${p.version} (${p.source})${p.status ? `: ${p.status}` : ""}`));
  const sites = finding.sites.slice(0, SHOWN_SITES).map((site) => siteRow(site, new Map(), true));
  const more = finding.sites.length - SHOWN_SITES;
  return h("div", { class: "card" },
    badge(finding.bucket), h("span", { class: "title" }, finding.title),
    h("div", { class: "meta" }, `${finding.provider} · ${deadline(finding)} · ${plural(finding.sites.length, "place")}`),
    finding.replacement ? h("p", {}, h("b", {}, "Replace with: "), finding.replacement) : null,
    pins, finding.notes ? h("p", {}, finding.notes) : null,
    h("p", {}, h("b", {}, "Source: "), link(finding.source, finding.source)),
    withSites && sites.length ? h("div", { class: "sites" }, sites, more > 0 ? showMore(finding.sites.slice(SHOWN_SITES)) : null) : null,
  );
}

async function toggleCode(button, site, after) {
  const open = after.nextElementSibling;
  if (open && open.tagName === "PRE") {
    open.remove();
    button.textContent = "Show code";
    return;
  }
  button.disabled = true;
  try {
    const query = new URLSearchParams({ file: site.file, line: String(site.line) });
    const response = await api(`/api/code?${query}`);
    const snippet = response.ok ? await response.json() : null;
    const pre = h("pre", { class: "code" }, snippet
      ? snippet.lines.map((text, i) => h("span", { class: snippet.start + i === site.line ? "hit" : null },
          h("i", {}, snippet.start + i), text))
      : h("span", {}, "This code isn't available any more. Rescan to refresh."));
    after.after(pre);
    button.textContent = "Hide code";
  } catch (error) {
    if (error instanceof NeedToken) login();
  } finally {
    button.disabled = false;
  }
}

function showMore(rest) {
  const button = h("button", { type: "button" }, `Show ${plural(rest.length, "more place")}`);
  const row = h("div", { class: "site" }, button);
  button.addEventListener("click", () => row.replaceWith(...rest.map((site) => siteRow(site, new Map(), true))));
  return row;
}

function siteRow(site, hits, withFile = false) {
  const button = h("button", { type: "button" }, "Show code");
  const where = withFile ? `${site.file}:${site.line}` : `line ${site.line}`;
  const row = h("div", { class: "site" },
    h("span", { class: "ln mono" }, where), h("code", {}, site.symbol),
    h("span", { class: "muted" }, site.kind), ...(hits.get(`${site.file}:${site.line}:${site.symbol}`) || []).map(badge),
    button);
  button.addEventListener("click", () => toggleCode(button, site, row));
  return row;
}

function apiDetail(id) {
  const row = data.apis.find((r) => r.id === id);
  if (!row) return [h("a", { class: "back", href: "#/" }, "← Overview"), h("p", { class: "empty" }, "This API isn't in the latest scan.")];
  const usage = data.scan.apis.find((u) => `${u.ecosystem}:${u.provider}` === id);
  const findings = data.check.findings.filter((f) => row.findings.includes(f.id));
  const hits = new Map();
  for (const f of findings) for (const s of f.sites) {
    const key = `${s.file}:${s.line}:${s.symbol}`;
    hits.set(key, [...(hits.get(key) || []), f.bucket]);
  }
  const byFile = new Map();
  for (const site of usage.call_sites) byFile.set(site.file, [...(byFile.get(site.file) || []), site]);
  const files = [...byFile.entries()].map(([file, sites], i) => h("details", { class: "file", open: i < 3 },
    h("summary", {}, h("span", { class: "mono" }, file), h("span", { class: "muted" }, ` · ${plural(sites.length, "place")}`)),
    sites.map((site) => siteRow(site, hits))));
  return [
    h("a", { class: "back", href: "#/" }, "← Overview"),
    h("h1", {}, row.provider),
    h("p", { class: "sub" }, `${row.package} · ${row.language}`, row.declared ? ` · asks for ${row.declared}` : "",
      row.version ? ` · uses ${row.version}` : "", ` · ${plural(row.places, "place")} in ${plural(row.files, "file")}`),
    h("h2", {}, findings.length ? `Deprecations that affect it (${findings.length})` : "Deprecations"),
    findings.length ? findings.map((f) => findingCard(f)) : h("p", { class: "empty" }, "Nothing in the knowledge base affects how this code uses it."),
    h("h2", {}, "Where your code uses it"),
    files.length ? files : h("p", { class: "empty" }, "Only declared as a dependency; the code never calls it."),
  ];
}

function deadlines() {
  const { check } = data;
  const dated = check.findings.filter((f) => f.sunset).sort((a, b) => a.sunset.localeCompare(b.sunset));
  const undated = check.findings.filter((f) => !f.sunset);
  const providerLink = (f) => {
    const row = data.apis.find((r) => r.findings.includes(f.id));
    return row ? h("a", { href: apiHref(row) }, f.provider) : f.provider;
  };
  const item = (f) => h("li", {},
    h("span", { class: `dot ${CLASS[f.bucket]}`, "aria-hidden": "true" }),
    h("div", { class: "card" },
      h("div", {}, h("span", { class: "when" }, f.sunset ? day(f.sunset) : "No date"), " ", badge(f.bucket)),
      h("div", {}, h("b", {}, f.title)),
      h("div", { class: "meta" }, providerLink(f), ` · ${deadline(f)} · ${plural(f.sites.length, "place")}`),
      f.replacement ? h("p", {}, h("b", {}, "Replace with: "), f.replacement) : null));
  const items = [];
  let todayShown = false;
  for (const f of dated) {
    if (!todayShown && f.days_left > 0) {
      items.push(h("li", { class: "today" }, `Today, ${day(check.as_of)}`));
      todayShown = true;
    }
    items.push(item(f));
  }
  if (!todayShown) items.push(h("li", { class: "today" }, `Today, ${day(check.as_of)}`));
  return [
    h("h1", {}, "Deadlines"),
    h("p", { class: "sub" }, "When each deprecation that affects this code takes effect, earliest first."),
    dated.length ? h("ol", { class: "timeline" }, items) : h("p", { class: "empty" }, "No dated deprecations affect this code."),
    undated.length ? [h("h2", {}, `No date set yet (${undated.length})`), ...undated.map((f) => findingCard(f, false))] : null,
  ];
}

function settings() {
  const status = data.status;
  const box = h("textarea", { id: "exclude", rows: 5, spellcheck: "false" }, status.exclude.join("\n"));
  const flags = [status.root, ...status.exclude.flatMap((p) => ["-x", p])].map((a) => JSON.stringify(a)).join(" ");
  return [
    h("h1", {}, "Settings"),
    h("label", {}, "Folder"), h("p", { class: "mono" }, status.root),
    h("label", { for: "exclude" }, "Folders and files to ignore"), box,
    h("p", { class: "help" }, "One glob per line, matched against names and paths inside the folder, such as ",
      h("code", {}, "tests"), " or ", h("code", {}, "examples/*"), ". These last until you stop the dashboard; ",
      "to start with them next time, run ", h("code", {}, `deprecify ui ${flags}`), "."),
    h("div", { class: "row" }, h("button", { class: "primary", type: "button", onclick: () =>
      rescan(box.value.split("\n").map((p) => p.trim()).filter(Boolean)) }, "Save and rescan")),
    h("label", {}, "Privacy"),
    h("p", { class: "help" }, "This page and its data come from the server on your machine, which only answers ",
      "requests that carry the access token. Deprecify sends nothing anywhere: no telemetry, and no AI calls ",
      "unless you ask for AI fixes."),
    h("label", { for: "ai-key" }, "Anthropic API key, for AI fixes"), aiKeyForm(),
  ];
}

// The key goes to this machine's keychain and never comes back to the page.
function aiKeyForm() {
  const state = h("p", { class: "help", role: "status" }, "Checking…");
  const input = h("input", { type: "password", id: "ai-key", autocomplete: "off", spellcheck: "false" });
  const send = async (method, body) => {
    try {
      const response = await api("/api/ai-key", body === undefined ? { method } : {
        method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      const result = await response.json();
      input.value = "";
      state.textContent = response.ok
        ? (result.saved ? "A key is saved in this machine's keychain." : `No key saved. AI fixes will use ${result.source}.`)
        : result.error;
    } catch (error) {
      if (error instanceof NeedToken) login();
    }
  };
  send("GET");
  return [
    input,
    h("div", { class: "row" },
      h("button", { class: "primary", type: "button", onclick: () => send("POST", { key: input.value }) }, "Save key"),
      h("button", { type: "button", onclick: () => send("DELETE") }, "Forget key")),
    state,
    h("p", { class: "help" }, "Only needed for ", h("code", {}, "deprecify migrate --verify --allow-llm"),
      ". Signing in with ", h("code", {}, "ant auth login"), " works too, with no key to keep, as does ",
      h("code", {}, "ANTHROPIC_API_KEY"), ". The key is sent only to Anthropic's API, never to Deprecify."),
  ];
}

// ---- Routing ---------------------------------------------------------------------

function route() {
  const hash = location.hash || "#/";
  const page = hash.startsWith("#/api/") ? "overview" : hash.slice(2).split("/")[0] || "overview";
  for (const a of document.querySelectorAll("nav a")) {
    if (a.dataset.page === page) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  }
  if (!data) return;
  if (hash.startsWith("#/api/")) render(apiDetail(decodeURIComponent(hash.slice(6))));
  else if (page === "deadlines") render(deadlines());
  else if (page === "settings") render(settings());
  else if (page === "models") models(decodeURIComponent(hash.split("/")[2] || ""));
  else render(overview());
  document.title = `Deprecify · ${page[0].toUpperCase()}${page.slice(1)}`;
}

window.addEventListener("hashchange", () => {
  if (location.hash.includes("token=")) takeToken();
  route();
  view.focus({ preventScroll: true });
  scrollTo(0, 0);
});
document.getElementById("rescan").addEventListener("click", () => rescan());
takeToken();
load();
