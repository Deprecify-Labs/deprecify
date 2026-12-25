// How healthy the code is, and what to do first.

import { h, plural } from "../dom.js";
import { KIND, problems, scoreWithout, store } from "../store.js";
import { card, empty, facts, problemRow, severityBar } from "../parts.js";
import { scoreLine } from "../charts.js";

const FIRST = 5;

function change(days) {
  const [before, now] = days.slice(-2);
  if (!now) return "First scan";
  const by = now.score - before.score;
  return by ? `${by > 0 ? "Up" : "Down"} ${Math.abs(by)} from last scan` : "Same as last scan";
}

// The score as a sun over the horizon: the healthier the code, the higher it stands.
function sky() {
  const { now } = store.report.score;
  return h("div.sky", h("i.sun", { style: { "--height": now / 100 }, "aria-hidden": "true" }),
    h("p.score", { "aria-label": `Health score ${now} of 100` }, String(now), h("small", " of 100")),
    h("p", store.report.days.length ? change(store.report.days) : "Health score"));
}

function summary() {
  const list = problems(), worst = list.filter((p) => p.severity === "critical").length;
  const first = list.slice(0, FIRST), after = scoreWithout(first.map((p) => p.id));
  const read = h("span.muted.space", { role: "status" });
  const days = store.report.days;
  return h("section.card.summary", { "aria-label": "Health" },
    h("div", sky(), h("div.ground",
      h("div", h("p", h("b", worst ? plural(worst, "critical problem") : "Nothing critical"),
        h("span.muted", list.length ? ` of ${list.length}` : "")), severityBar(list)),
      first.length ? h("p.muted", first.length < list.length ? `Fixing the first ${first.length} brings it to ${after}.` : `Fixing ${first.length > 1 ? "them" : "it"} brings it to ${after}.`)
        : h("p.muted", "Nothing to fix."))),
    h("div.inside", h("div.line", h("h2", "Last 90 days"), read),
      days.length ? scoreLine(days, 90, 190, read, moved) : h("p.muted", "Scores are saved each time you open the dashboard at home.")));
}

// What a day changed: its new problem, or the one that went away.
export function moved(d) {
  const say = (word, list, count) => `${word}: ${list[0].title}${count > 1 ? `, and ${count - 1} more` : ""}`;
  if (d.new_count) return say("New", d.new, d.new_count);
  return d.gone_count ? say("Gone", d.gone, d.gone_count) : "";
}

function byKind() {
  const kinds = Object.keys(KIND).map((kind) => [kind, problems().filter((p) => p.kind === kind).length])
    .filter(([kind, n]) => n || store.report.checked.includes(kind));
  const most = Math.max(1, ...kinds.map(([, n]) => n));
  return h("div.kinds", kinds.map(([kind, n]) => h("a", {
    href: "#/problems", onclick: () => Object.assign(store, { kind, severity: "", query: "" }), "aria-label": `${KIND[kind]}: ${n}`,
  }, h("span", KIND[kind]), h("i", { style: { width: `${(n / most) * 100}%` } }), h("b", n))));
}

function whatWasRead() {
  const { read, services, repo } = store.report;
  const languages = Object.entries(read.languages).sort((a, b) => b[1] - a[1]).map(([name]) => name).join(", ");
  return facts([
    ["Files read", read.files.toLocaleString("en-GB")], ["Languages", languages],
    ["Services your code uses", String(services.length)], ["Known shutdowns checked", String(read.shutdowns)],
    ["Commit", repo.commit.slice(0, 7)],
  ], true);
}

function unread() {
  const { unread: files, stale } = store.report.read;
  return [stale ? h("p.notice", stale) : null, files.length ? h("details.card.notes", h("summary", h("b", `${plural(files.length, "file")} couldn't be read`),
    h("span.muted", "so nothing in them was checked")), h("ul", files.slice(0, 100).map((line) => h("li.mono", line)))) : null];
}

export function overview() {
  const list = problems(), { files, unread: missed } = store.report.read;
  if (!files && !list.length) return h("div.page", empty("No code here to check",
    missed.length ? "The files below couldn't be read." : "Deprecify reads Python, JavaScript, TypeScript and Java. Open the dashboard in a folder with code in one of them."), unread());
  return h("div.page", unread(), summary(), h("div.two",
    card("Needs you now", h("a.button.quiet", { href: "#/problems" }, "All problems"),
      list.length ? list.slice(0, FIRST).map((p) => problemRow(p)) : h("p.muted.inside", `Nothing found in ${plural(files, "file")}.`)),
    h("div.stack", card("Problems by type", null, h("div.inside", byKind())), card("What was read", null, h("div.inside", whatWasRead())))));
}
