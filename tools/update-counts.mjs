/* Fills the numbers on index.html from nodo's own data (github.com/gianmariasisti-afk/nodo-data), so they never go stale.
   <b data-n="meps">717</b>                          the text becomes the number
   <i data-flex="group.EPP" style="flex:183;...">    the bar takes the number as its width
   Keys: meps, cabinet, files, stage.<stage id>, group.<group>. Nothing is written when a number looks wrong.
   Usage: node tools/update-counts.mjs [folder with the data files]   (default: read from GitHub) */
import fs from "node:fs";
import path from "node:path";

const dir = process.argv[2], PAGE = new URL("../index.html", import.meta.url);
const read = async (n) => {
  if (dir) return JSON.parse(fs.readFileSync(path.join(dir, n), "utf8"));
  const r = await fetch(`https://raw.githubusercontent.com/gianmariasisti-afk/nodo-data/main/v1/${n}`);
  if (!r.ok) throw new Error(`${n}: HTTP ${r.status}`);
  return r.json();
};
const meps = (await read("lite/meps.json")).meps, ec = await read("lite/commission.json"), files = (await read("files.json")).files;
const staff = (ec.college || []).reduce((n, c) => n + (c.cabinet || []).length, 0);
const N = { meps: meps.length, cabinet: staff, files: files.length };
const count = (xs, k, pre) => { for (const x of xs) N[pre + x[k]] = (N[pre + x[k]] || 0) + 1; };
count(meps, "group", "group."); count(files, "stage", "stage.");
if (N.meps < 690 || N.meps > 720 || staff < 300 || staff > 800 || N.files < 20) { console.error("Numbers look wrong, nothing written:", N); process.exit(1); }

const key = (k) => k.replace(/&amp;/g, "&"), missing = [];
const val = (k) => { const v = N[key(k)]; if (v === undefined) { if (!/^(stage|group)\./.test(k)) missing.push(k); return 0; } return v; };
const old = fs.readFileSync(PAGE, "utf8");
const html = old.replace(/(data-n="([^"]+)"[^>]*>)\d+(<)/g, (_, a, k, z) => a + val(k) + z)
  .replace(/(data-flex="([^"]+)" style="flex:)\d+/g, (_, a, k) => a + val(k));
const shown = (pre) => [...html.matchAll(new RegExp(`data-n="(${pre}\\.[^"]+)"[^>]*>(\\d+)<`, "g"))].reduce((n, m) => n + Number(m[2]), 0);
if (missing.length || shown("group") !== N.meps || shown("stage") !== N.files) { console.error("The page's groups or stages do not add up to the data, nothing written:", missing, shown("group"), shown("stage"), N); process.exit(1); }
if (html !== old) fs.writeFileSync(PAGE, html);
console.log(html === old ? "Already in step." : "Updated.", JSON.stringify(N));
