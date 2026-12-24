// The "Model changes" page: is the new model as good? Prompts and answers come from saved
// files, so, like everything else here, they reach the page as text, never as HTML.
import { api, day, h, login, NeedToken, plural, render } from "./app.js";

const TONE = { safe: "later", "not safe": "overdue", "not enough data": "d30" };
const TITLE = { safe: "Safe to switch", "not safe": "Not safe to switch", "not enough data": "Not enough data yet" };
const STATE = {
  broke: ["overdue", "broke"], worse: ["d30", "worse, not confirmed"], better: ["later", "better"],
  same: ["none", "same"], "not checked": ["nodate", "not checked"], "could not run": ["nodate", "couldn't run"],
};
const SHOWN = 25;
let saved = null; // the latest /api/comparisons

const pill = ([tone, text]) => h("span", { class: `badge ${tone}` }, text);
const percent = (n) => (n === null ? "–" : `${(n * 100).toFixed(1)}%`);
const points = (n) => `${n > 0 ? "+" : ""}${(n * 100).toFixed(1)}`;
const money = (n) => (n === null ? "–" : `$${n.toFixed(2)}`);
const seconds = (n) => (n === null ? "–" : `${n.toFixed(1)} s`);
const href = (result) => `#/models/${encodeURIComponent(result.file)}`;

export async function models(file) {
  try {
    const response = await api("/api/comparisons");
    if (!response.ok) throw new Error();
    saved = await response.json();
  } catch (error) {
    if (error instanceof NeedToken) return login();
    return render(h("p", { class: "empty error" }, "Couldn't load the comparisons. Is `deprecify ui` still running?"));
  }
  if (!location.hash.startsWith("#/models")) return undefined; // they went elsewhere meanwhile
  const found = saved.results.find((r) => r.file === file);
  return render(file ? detail(found) : list());
}

function command(text) {
  const button = h("button", { type: "button", onclick: async () => {
    try {
      await navigator.clipboard.writeText(text);
      button.textContent = "Copied";
    } catch {
      button.textContent = "Select it to copy";
    }
  } }, "Copy");
  return h("div", { class: "command" }, h("code", {}, text), button);
}

function when(row) {
  if (!row.sunset) return "retiring, no date set";
  if (row.days_left > 0) return `retires ${day(row.sunset)}, in ${plural(row.days_left, "day")}`;
  return `retired ${day(row.sunset)}`;
}

function list() {
  const { results, switches } = saved;
  const done = new Set(results.map((r) => r.old.model));
  const todo = switches.filter((row) => !done.has(row.old));
  return [
    h("h1", {}, "Model changes"),
    h("p", { class: "sub" }, "Changing a model's name is easy. This shows whether the new one answers as well, on your own prompts."),
    results.length
      ? h("div", { class: "results" }, results.map((r) => h("a", { class: `card result ${TONE[r.verdict] || "nodate"}`, href: href(r) },
          pill([TONE[r.verdict] || "nodate", r.verdict]), r.example ? [" ", pill(["nodate", "made-up example"])] : null,
          h("span", { class: "title" }, `${r.old.model} → ${r.new.model}`),
          h("span", { class: "meta" }, `${r.name} · ${plural(r.checked, "prompt")} checked · ${day(r.date.slice(0, 10))}`))))
      : h("div", { class: "empty" },
          h("p", {}, h("b", {}, "No comparisons yet."), " See what one looks like, with made-up models, no key and no cost:"),
          command("deprecify compare --example"),
          h("p", { class: "help" }, "Run it in this folder, then open this page again.")),
    todo.length ? [
      h("h2", {}, "Retiring models in this code"),
      h("p", { class: "sub" }, "Compare each one with the model its provider names, before you change it."),
      ...todo.map((row) => h("div", { class: "card" },
        h("span", { class: "title" }, `${row.old} → ${row.new}`),
        h("div", { class: "meta" }, `${row.provider} · ${when(row)} · ${plural(row.places, "place")} in this code`),
        command(`deprecify compare prompts.jsonl --from ${row.old} --to ${row.new}`))),
    ] : null,
  ];
}

function gap(n) {
  const size = Math.abs(n * 100).toFixed(1);
  if (size === "0.0") return "Both models pass as often.";
  return `The new model passes ${size} points ${n < 0 ? "less" : "more"} often.`;
}

// Where the difference lies: the likely range as a bar, with "no change" and the limit marked.
function range(result) {
  if (!result.range || result.range.length !== 2) return null;
  const [low, high] = result.range;
  const edge = Math.max(0.1, result.margin * 1.6, Math.abs(low), Math.abs(high)) * 1.08;
  const at = (n) => `${((n + edge) / (2 * edge)) * 100}%`;
  const bar = h("div", { class: "span" });
  bar.style.left = at(low);
  bar.style.width = `calc(${at(high)} - ${at(low)})`;
  const mark = (n, text, name) => {
    const el = h("div", { class: `mark ${name}` }, h("span", {}, text));
    el.style.left = at(n);
    return el;
  };
  return h("div", { class: "card" },
    h("b", {}, gap(result.difference)), ` Likely between ${points(low)} and ${points(high)} points.`,
    h("div", { class: "range", "aria-hidden": "true" }, bar, mark(0, "no change", "zero"), mark(-result.margin, `limit ${points(-result.margin)}`, "limit")));
}

function side(name, data) {
  return h("div", { class: "answer" },
    h("div", { class: "meta" }, h("b", {}, name), ` passed ${data.passed} of ${data.runs}`),
    data.wrong.map((text) => h("p", { class: "wrong" }, text)),
    h("pre", {}, data.answer || "(nothing)"));
}

function item(result, found) {
  return h("details", { class: "file", open: found.state === "broke" },
    h("summary", {}, pill(STATE[found.state] || STATE["not checked"]), " ", h("b", {}, found.id),
      found.critical ? h("span", { class: "muted" }, " · critical") : null,
      found.rerun && found.state === "same" ? h("span", { class: "muted" }, " · passed when run again") : null),
    h("div", { class: "answer asked" }, h("div", { class: "meta" }, h("b", {}, "Prompt")), h("pre", {}, found.prompt || "(nothing)")),
    h("div", { class: "pair" }, side(result.old.model, found.old), side(result.new.model, found.new)));
}

const changed = (i) => i.old.answer !== i.new.answer;
const FILTERS = [
  ["Broken", (i) => i.state === "broke" || i.state === "worse"], ["Critical", (i) => i.critical],
  ["Answer changed", changed], ["All", () => true],
];

function items(result) {
  const box = h("div", {});
  const buttons = FILTERS.map(([name, keep]) => {
    const kept = result.items.filter(keep);
    const button = h("button", { type: "button", "aria-pressed": "false", onclick: () => show(button, kept, SHOWN) }, `${name} (${kept.length})`);
    return [button, kept];
  });
  function show(button, kept, count) {
    for (const [other] of buttons) other.setAttribute("aria-pressed", String(other === button));
    const more = kept.length - count;
    box.replaceChildren(...(kept.length ? kept.slice(0, count).map((i) => item(result, i)) : [h("p", { class: "empty" }, "None.")]));
    if (more > 0) box.append(h("button", { type: "button", onclick: () => show(button, kept, count + 100) }, `Show ${plural(Math.min(more, 100), "more prompt")}`));
  }
  const [first, kept] = buttons.find(([, found]) => found.length) || buttons[0];
  show(first, kept, SHOWN);
  return [h("div", { class: "row filters" }, buttons.map(([button]) => button)), box];
}

function detail(result) {
  const back = h("a", { class: "back", href: "#/models" }, "← Model changes");
  if (!result) return [back, h("p", { class: "empty" }, "This comparison isn't saved here any more.")];
  const { old, new: next } = result;
  const rows = [["Passed the checks", percent(old.pass_rate), percent(next.pass_rate)],
    ["Cost of 1,000 calls", money(old.cost_per_1000), money(next.cost_per_1000)],
    ["Typical time", seconds(old.seconds), seconds(next.seconds)], ["Refused to answer", old.refused, next.refused]];
  return [
    back,
    h("section", { class: `verdict ${TONE[result.verdict] || "nodate"}` },
      result.example ? h("p", {}, h("span", { class: "badge nodate" }, "Example: made-up models and answers")) : null,
      h("h1", {}, TITLE[result.verdict] || result.verdict),
      h("p", { class: "sub" }, `${old.model} → ${next.model} · ${result.name} · ${day(result.date.slice(0, 10))}`),
      result.reasons.map((text) => h("p", {}, `${text[0].toUpperCase()}${text.slice(1)}.`)),
      result.verdict === "safe" ? h("p", {}, `On these prompts, for these checks. A problem in up to ${percent(result.could_miss)} of prompts like these could still go unseen.`) : null),
    h("div", { class: "panel numbers" }, h("table", {},
      h("thead", {}, h("tr", {}, h("th", {}, ""), h("th", { class: "num" }, old.model), h("th", { class: "num" }, next.model))),
      h("tbody", {}, rows.map(([name, a, b]) => h("tr", {}, h("td", {}, name), h("td", { class: "num" }, a), h("td", { class: "num" }, b)))))),
    range(result),
    h("h2", {}, "Prompts and answers"), items(result),
    h("h2", {}, "What this rests on"),
    h("ul", {}, h("li", {}, `${result.checked} of ${plural(result.prompts, "prompt")} checked, ${plural(result.runs, "run")} each on both models. What looked broken was run again.`),
      result.notes.map((text) => h("li", {}, `${text[0].toUpperCase()}${text.slice(1)}.`)),
      h("li", {}, "Not covered: anything outside these prompts, and anything their checks don't look at, such as tone.")),
  ];
}
