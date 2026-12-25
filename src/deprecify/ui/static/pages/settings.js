// What is skipped, ignored and allowed, and how the dashboard looks.

import { copyButton, day, h, segments } from "../dom.js";
import { call, store } from "../store.js";
import { card } from "../parts.js";
import { draw, save } from "../app.js";

const row = (title, text, ...side) => h("div.setting", h("div", title ? h("b", title) : null, text ? h("p.muted", text) : null), side);

function internet() {
  return card("What uses the internet", null, row("Nothing", "The dashboard reads your files and the list of shutdowns that came with it. It sends nothing."));
}

function skipped() {
  const list = store.report.skip;
  const change = (skip, said) => save("skip", { skip }, `${said}. Scan again to use this.`);
  const input = h("input.field", { type: "text", placeholder: "A folder or file, such as tests/fixtures", "aria-label": "Folder to skip", "data-key": "skip" });
  const add = () => input.value.trim() && change([...new Set([...list, input.value.trim()])], "Added");
  return card("Folders to skip", h("span.muted", "Shared in deprecify.toml"),
    list.map((name) => h("div.setting", h("span.mono", name), h("button.button", {
      type: "button", "aria-label": `Stop skipping ${name}`, onclick: () => change(list.filter((n) => n !== name), "Removed"),
    }, "Remove"))),
    h("form.setting", { onsubmit: (event) => { event.preventDefault(); add(); } }, input, h("button.button", { type: "submit" }, "Add")));
}

function ignored() {
  const list = store.report.ignored;
  return card("Ignored problems", h("span.muted", "Shared in deprecify.toml"), list.length
    ? list.map((p) => row(p.title, `${p.reason || "No reason given"}. ${p.until ? `Until ${day(p.until)}` : "Until something changes"}.`,
      h("button.button", { type: "button", "aria-label": `Show again: ${p.title}`, onclick: () => save("unignore", { problem: p.id }, "Back in the list") }, "Show again")))
    : row("", "Nothing is ignored."));
}

// The key goes to this computer's keychain, and never comes back to the page.
function aiKey() {
  const state = h("p.muted", { role: "status" }, "Looking for a key…");
  const input = h("input.field", { type: "password", autocomplete: "off", spellcheck: "false", "aria-label": "Anthropic API key", placeholder: "Anthropic API key" });
  const send = async (method, body) => {
    try {
      const { ok, body: said } = await call("ai-key", body, method);
      input.value = "";
      state.textContent = !ok ? said.error : said.saved ? "A key is saved in this computer's keychain." : `No key saved here. They would use ${said.source}.`;
    } catch {
      state.textContent = "The dashboard has stopped.";
    }
  };
  send("GET");
  return card("AI fixes", h("span.muted", "Off until you ask"),
    row("Use your own Anthropic key", "Only for fixes that no recipe covers, with a spending limit that you set. The key stays in this computer's keychain, and is only ever sent to Anthropic."),
    h("form.setting", { onsubmit: (event) => { event.preventDefault(); send("POST", { key: input.value }); } }, input,
      h("button.button", { type: "submit" }, "Save key"), h("button.button.quiet", { type: "button", onclick: () => send("DELETE") }, "Forget key")),
    h("div.setting", state, copyButton("deprecify migrate --verify --allow-llm", "Copy the command")));
}

async function colours(value) {
  store.settings.colours = value;
  draw();
  await call("settings", { colours: value }).catch(() => {});
}

export function settingsPage() {
  return h("div.page.narrow", h("h1", "Settings"), internet(), skipped(), ignored(), aiKey(),
    card("Look", null, h("div.setting", h("span", "Colours"),
      segments([["light", "Light"], ["dark", "Night"], ["auto", "Same as my computer"]], store.settings.colours, colours, "Colours"))));
}
