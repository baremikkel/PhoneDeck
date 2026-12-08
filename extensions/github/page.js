"use strict";
// Phone-side code for this extension (loaded by web/app.js)
(() => {
let heatKey = "", repoKey = "";
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
function ago(iso) {
  const s = (Date.now() - new Date(iso)) / 1000;
  if (s < 3600) return `${Math.max(1, Math.round(s / 60))} min`;
  if (s < 86400) return `${Math.round(s / 3600)} t`;
  return `${Math.round(s / 86400)} d`;
}

// the repositories you committed to (public, and private with your own token)
function renderRepos(gh) {
  const r = gh?.repos;
  setText("gh.repostat", r?.repos ? `${r.commits} commits · ${r.days} dage` : "");
  const key = JSON.stringify([r, layoutGen, Math.floor(Date.now() / 60000)]);
  if (key === repoKey) return;
  repoKey = key;
  $$("[data-gh-repos]").forEach((box) => {
    if (!r || (!r.repos && !r.error)) { box.replaceChildren(el("div", { className: "gh-empty", textContent: gh?.error || "Henter …" })); return; }
    const sort = settingOf(box, "sort", "last"), count = settingOf(box, "count", "all");
    let list = [...(r.repos || [])];
    if (sort === "commits") list.sort((a, b) => b.commits - a.commits);
    if (count !== "all") list = list.slice(0, +count);
    const most = Math.max(1, ...list.map((x) => x.commits));
    const rows = list.map((x) => {
      const owner = x.name.split("/")[0];
      const name = owner.toLowerCase() === (gh.user || "").toLowerCase() ? x.name.split("/")[1] : x.name;
      const title = el("span", { className: "gh-name" });
      if (x.private) { const lock = el("i", { className: "ic", title: "Privat" }); drawIcon(lock, "lock"); title.append(lock); }
      title.append(name);
      const bar = el("div", { className: "bar" }, el("i"));
      bar.firstChild.style.width = (x.commits / most) * 100 + "%";
      return el("div", { className: "gh-repo" + (x.private ? " private" : "") }, title,
        el("span", { className: "gh-num", textContent: `${x.commits}` }),
        el("small", { textContent: ago(x.last) }), bar);
    });
    if (r.error) rows.unshift(el("div", { className: "gh-err", textContent: "⚠ " + r.error }));
    box.replaceChildren(...(rows.length ? rows : [el("div", { className: "gh-empty", textContent: `Ingen commits de sidste ${r.days} dage` })]));
  });
}

function renderGitHub(gh) {
  renderRepos(gh);
  if (gh?.error && !gh.days) setText("gh.user", gh.error);
  else if (gh?.user) setText("gh.user", "@" + gh.user);
  if (!gh?.days) return;
  setText("gh.total", String(gh.total));
  setText("gh.today", String(gh.today));
  setText("gh.streak", String(gh.streak));
  const key = JSON.stringify([gh.updated, layoutGen, window.innerWidth, window.innerHeight]);
  if (key === heatKey) return;  // only redraw when the data or the size changed
  heatKey = key;
  $$('canvas[data-heat="github"]').forEach((c) => {
    const span = settingOf(c, "span", "fit");
    let days = gh.days;
    if (/^\d+$/.test(span)) {  // the latest N weeks (GitHub's days start on a Sunday)
      const partial = days.length % 7 || 7;
      days = days.slice(Math.max(0, days.length - partial - (+span - 1) * 7));
    }
    heatmap(c, days[0].date, days.map((d) => d.level), css("--gh"),
      { palette: GH_PALETTE, counts: days.map((d) => d.count), unit: "bidrag",
        sunday: true, all: span !== "fit" });
  });
}

PhoneDeck.register("github", {
  render: renderGitHub,
  rebuilt() { repoKey = ""; },
  widgets: {
    github: `<div class="card heat" style="--accent: var(--gh)" data-settings='[{"key": "span", "name": "Vis", "default": "fit", "choices": [["fit", "Automatisk – hele året når der er plads"], ["year", "Altid hele året"], ["26", "Seneste 6 måneder"], ["13", "Seneste 3 måneder"]]}]'>
    <header><span class="label">GitHub</span><span class="sub" data-opt="stats" data-opt-name="Tal"><b data-b="gh.total">–</b> bidrag · <b data-b="gh.streak">–</b> dage i træk</span></header>
    <canvas class="heatmap" data-heat="github"></canvas></div>`,
  },
});
})();
