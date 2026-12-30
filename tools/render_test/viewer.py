"""Build a local, read-only capture browser for a checked render_test run."""
import argparse
import json
import os
from pathlib import Path
import sys
from urllib.parse import quote

from catalog import CATALOG
from reports import load, observations, validate_review, within, write_report


def reviewed(root):
    reviews = {}
    if (root/"reviews.jsonl").exists():
        for line in (root/"reviews.jsonl").read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            reviews[item["code"], item["sha256"]] = item
    for shot in observations(root):
        review = reviews.get((shot["code"], shot["sha256"]))
        if review:
            validate_review(root, shot, review)
            shot.update(review=review, status=review["status"])
        yield shot


def pairing(root, baseline):
    """Reuse a recorded pairing only after revalidating both original manifests."""
    main = load(root/"run.json")
    prior = load(baseline/"run.json")
    if (baseline == root or not main.get("compare") or
            any(main[k] != prior.get(k) for k in ("schema", "settings", "resolutions", "chunks", "archives")) or
            any(main["port"]["files"]["main/"+c] != prior["port"]["files"]["main/"+c] for c in CATALOG)):
        raise ValueError("use the matching --compare run with the same archives, settings and plans")
    return {entry["code"]: entry for entry in observations(baseline)}


def relative(root, folder, key):
    path = within(folder, key)
    if path.suffix.lower() not in (".jpg", ".jpeg", ".tga", ".png"):
        raise ValueError("unsupported capture format")
    return quote(Path(os.path.relpath(path, root.resolve())).as_posix(), safe="/-._~")


def collect(root, baseline=None):
    if baseline:
        prior = pairing(root, baseline)
    rows = []
    for row in reviewed(root):
        row["url"] = relative(root, root, row["file"])
        if baseline:
            peer = prior.get(row["code"])
            stamp = row.get("comparison", {}).get("baseline")
            if stamp:
                if (not peer or peer["sha256"] != stamp["sha256"] or
                        peer["parameters"] != row["parameters"] or not peer["batch_complete"]):
                    raise ValueError(f"baseline changed at {row['code']}")
                row["before"] = relative(root, baseline, peer["file"])
        if "review" in row:
            # This page never exports absolute file names or embeds original frames.
            row["review"].pop("original", None)
        rows.append(row)
    if not rows:
        raise ValueError("no indexed frames yet")
    return rows

PAGE = r"""<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src 'self' file:; base-uri 'none'">
<title>CODPORT-SP · Кадры render_test</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;max-width:1760px;padding:20px 3%;background:#101516;color:#e3e7e4;font:15px/1.48 system-ui,sans-serif}
header,nav,.line{display:flex;align-items:center;gap:12px;flex-wrap:wrap}header{justify-content:space-between;margin-bottom:16px}
strong,h1,h2{color:#fafcf9}h1,h2{margin:0;font-weight:600;overflow-wrap:anywhere}h1{font-size:20px}h2{font-size:18px}
.small,small{font-size:13px;color:#b8c2c2}code,pre{font:13px/1.55 ui-monospace,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere}
button,select,input{font:inherit;color:inherit;background:#1a2224;border:1px solid #495453;border-radius:6px;padding:.44em .7em;max-width:100%}
button:not(:disabled),select,summary,input[type=range]{cursor:pointer}button:disabled{opacity:.5}button:hover:not(:disabled),:focus-visible{border-color:#9bdad7;outline:1px solid #9bdad7}
nav{padding:14px 0;border-block:1px solid #34403e}input[type=search]{flex:1;min-width:170px}
input[type=range]{padding:0;accent-color:#e8c278;flex:1;min-width:140px}#entry{width:100%;margin-bottom:14px}
main{display:grid;grid-template-columns:minmax(0,2.4fr) minmax(270px,1fr);gap:22px;margin-top:18px}aside,section{min-width:0}
#frame{position:relative;background:#050707}img{display:block;width:100%;height:auto}#prevImg{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}
#divider{position:absolute;inset:0 50% 0 auto;width:1px;background:#ffe5a8}#compare{margin:14px 0}#compare span{font-size:13px}
#caption{padding:10px 0 0;justify-content:space-between}a{color:#acdeda}#name,#review,#warn{overflow-wrap:anywhere}
#status{border:1px solid #536161;font:600 12px monospace;border-radius:3px;padding:3px 6px}
#status[data-status=BROKEN],#status[data-status=MISSING],#warn{color:#f9b898}
#status[data-status=PASS],#status[data-status=VERIFIED]{color:#a7e4b7}
#status[data-status=PARTIAL]{color:#ffdc91}details{border-top:1px solid #3a4545;padding:10px 0}summary{font-weight:550}
#review{color:#e8c278}#chain{margin-top:16px}details pre{max-height:34vh;overflow:auto}#code{user-select:all;color:#b8e4de}
#empty{margin-top:2em}#err{background:#562f1d;padding:12px}[hidden]{display:none!important}
@media(max-width:900px){main{grid-template-columns:1fr}#entry{max-width:100%}body{padding:16px}nav{gap:7px}nav>*{flex:auto}}
</style></head>
<body>
<header><h1>CODPORT-SP <span class="small">/ render_test</span></h1>
<div class="line"><small id="count" aria-live="polite"></small>
<button id="back" title="Стрелка влево">← Назад</button><button id="forward" title="Стрелка вправо">Вперёд →</button></div></header>
<nav aria-label="Фильтры">
<select id="zone" aria-label="Зона"><option value="">Все зоны</option></select>
<select id="size" aria-label="Размер кадра"><option value="">Все размеры</option></select>
<select id="state" aria-label="Оценка"><option value="">Все оценки</option></select>
<select id="issue" aria-label="Событие"><option value="">Все события</option><option value="warn">Есть замечания</option>
<option value="diff">Различия</option><option value="same">Совпадения</option><option value="pair">Есть пара</option></select>
<input type="search" id="search" placeholder="Ресурс, код или причина" aria-label="Поиск"><button id="reset">Сбросить</button>
</nav>
<p id="empty" hidden>Под эти условия не подходит ни один кадр. Измените фильтр.</p>
<main id="viewer">
<section>
<select id="entry" aria-label="Перейти к объекту"></select>
<div id="frame"><img id="image" alt="Текущий кадр"><img id="prevImg" hidden alt="Предыдущая сборка"><div id="divider" hidden></div></div>
<p id="err" hidden>Браузер не открыл этот формат. Проверьте снимок по ссылке ниже.</p>
<div id="compare" class="line" hidden><span>Было</span><input id="split" type="range" min="0" max="100" value="50" aria-label="Граница сравнения"><span>Стало</span></div>
<div class="line" id="caption"><div class="line"><a id="open" target="_blank" rel="noopener">Открыть кадр</a>
<a id="prior" target="_blank" rel="noopener" hidden>Предыдущая сборка</a></div><small id="delta"></small></div>
</section>
<aside>
<div class="line"><span id="status"></span><small id="mode"></small></div>
<h2 id="name"></h2><code id="code"></code><p id="camera" class="small"></p>
<div id="warn"></div><p id="review"></p><div id="chain"></div>
<small>Оценки берутся из журнала рецензий. Событие отправки в рендерер и совпадение файлов сами по себе не подтверждают правильность кадра.</small>
</aside>
</main>
<script type="application/json" id="data">ROWS_HERE</script>
<script>
"use strict";
const el=id=>document.getElementById(id);
const rows=JSON.parse(el("data").textContent);
const names={game:"GAME",snapshot:"Снимок сервера",client:"CGAME",renderer:"Renderer",materials:"Материалы",
flight:"Полёт и остановка",binding:"Ресурс и крепление",link_state:"Связь моделей",layers:"Слои",
view_pose:"Оружие в руках",view_muzzle:"Дульная вспышка",camera:"Камера",parameters:"Условия",comparison:"Сравнение"};
const sizes=row=>row.code.split("/")[0], zones=row=>row.case.split("/")[0];
for(const [id,pick] of [["zone",zones],["size",sizes],["state",r=>r.status]]){
 for(const k of [...new Set(rows.map(pick))].sort())el(id).add(new Option(id==="zone"?"Зона "+k:k,k));
}
let view=[],index=0;
function note(r){return (r.comparison||{}).difference||"";}
function same(r){return ["identical","identical-pixels"].includes(note(r));}
function marked(r){return !r.batch_complete||r.flags.length||["MISSING","BROKEN"].includes(r.status);}
function allowed(r){
 for(const [id,val] of [["zone",zones(r)],["size",sizes(r)],["state",r.status]]){
  if(el(id).value&&el(id).value!==val)return false;
 }
 switch(el("issue").value){
  case "diff":if(!note(r)||same(r))return false;break;
  case "same":if(!same(r))return false;break;
  case "warn":if(!marked(r))return false;break;
  case "pair":if(!r.before)return false;
 }
 const words=[r.code,r.name,r.kind,r.mode,r.outcome,r.review?.reason,r.client?.route,r.renderer?.route,...r.flags];
 return words.join(" ").toLowerCase().includes(el("search").value.trim().toLowerCase());
}
function slide(){
 const pct=100-el("split").value;
 el("prevImg").style.clipPath="inset(0 "+pct+"% 0 0)";
 el("divider").style.right=pct+"%";
}
function show(next){
 index=Math.max(0,Math.min(next,view.length-1));
 el("empty").hidden=!!view.length;
 el("viewer").hidden=!view.length;
 el("back").disabled=index<=0;
 el("forward").disabled=index>=view.length-1;
 el("count").textContent=(view.length?index+1:0)+" / "+view.length+" · всего "+rows.length;
 const r=view[index]; if(!r)return;
 el("entry").value=String(index);
 el("name").textContent=r.name||r.client?.name||"Общий план";
 el("mode").textContent=[r.kind,r.mode,r.outcome].filter(Boolean).join(" · ");
 el("code").textContent=r.code;
 el("status").textContent=el("status").dataset.status=r.status;
 el("warn").textContent=[...(!r.batch_complete?["Неполная серия"]:[]),...r.flags].join(" · ");
 el("review").textContent=r.review?r.review.by+" — "+r.review.reason:"";
 const c=r.camera||{};
 el("camera").textContent=["Камера "+(c.camera||"—"),"время "+(c.time??"—")+" мс",sizes(r)].join(" · ");
 el("delta").textContent=note(r);
 const pair=!!r.before&&!/\.tga$/i.test(r.url);
 for(const id of ["compare","prevImg","divider"])el(id).hidden=!pair;
 el("prior").hidden=!r.before;
 el("err").hidden=true;
 el("open").href=r.url;
 el("image").src=r.url;
 if(r.before)el("prior").href=r.before;
 if(pair){el("prevImg").src=r.before;slide();}
 el("chain").replaceChildren();
 for(const [key,name] of Object.entries(names)){
  if(!(key in r))continue;
  const item=document.createElement("details"),title=document.createElement("summary"),body=document.createElement("pre");
  title.textContent=name+(r[key]?.route?" · "+r[key].route:"");
  body.textContent=r[key]==null?"Нет наблюдения":JSON.stringify(r[key],null,2);
  item.append(title,body);el("chain").append(item);
 }
}
function filter(){
 view=rows.filter(allowed);
 const choices=document.createDocumentFragment();
 view.forEach((r,i)=>choices.append(new Option((marked(r)?"!  ":"")+r.code+"  "+(r.name||""),String(i))));
 el("entry").replaceChildren(choices);show(0);
}
el("back").onclick=()=>show(index-1);el("forward").onclick=()=>show(index+1);
el("entry").onchange=()=>show(Number(el("entry").value));el("split").oninput=slide;
const filters=["zone","size","state","issue","search"];
for(const key of filters)el(key).oninput=filter;
el("reset").onclick=()=>{for(const key of filters)el(key).value="";filter();};
for(const id of ["image","prevImg"])el(id).onerror=()=>{el("err").hidden=false;};
document.addEventListener("keydown",event=>{
 if(["SELECT","INPUT"].includes(event.target.tagName)||event.ctrlKey||event.metaKey||event.altKey)return;
 if(event.key==="ArrowLeft")show(index-1);if(event.key==="ArrowRight")show(index+1);
});
filter();
</script></body></html>
"""


def build(root, baseline=None):
    root = Path(root).resolve()
    rows = collect(root, Path(baseline).resolve() if baseline else None)
    data = json.dumps(rows, ensure_ascii=True, separators=(",", ":"), allow_nan=False)
    safe = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    page = PAGE.replace("ROWS_HERE", safe)
    path = root/"inspection.html"
    write_report(path, page.encode("utf-8"))
    return path, len(rows), sum("before" in row for row in rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--baseline", type=Path, help="directory supplied to run.py --compare")
    options = cli.parse_args()
    try:
        page, total, pairs = build(options.out, options.baseline)
        print(page, total, "observations,", pairs, "pairs")
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
