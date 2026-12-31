"""Check complete study inventory and publish a readable acceptance map."""
import argparse,html,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def render(root=ROOT):
    data=json.loads((root/"study-scope.json").read_text());arc=json.loads((root/"architecture.json").read_text());groups={g["id"]:g["refs"] for g in arc["groups"]}
    assert data["schema"]=="outcome-study-scope-v1"
    refs={x for g in groups.values() for x in g};formal={p.name for p in (root/"experiments").iterdir() if (p/"record.json").is_file()};historic={f"EXP-{i:03d}" for i in range(1,31)}
    assert refs==formal|historic
    dirs={p.name for p in (root/"research-design").iterdir() if p.is_dir()}
    assert dirs==(formal|set(data["supplements"])),"Unclassified research design"
    covered=set();supplement=set();ids=set()
    md=["# Study-wide coverage and acceptance map","",data["mission"],"",data["historical_policy"],"",f"**Inventory:** {len(historic)} frozen historical reports; {len(formal)} versioned evidence bundles; {len(supplement|set(data['supplements']))} supplemental design directories. These counts are not a progress score.","","| Scope | Status | Evidence groups | Next acceptance test |","|---|---|---|---|"];blocks=[]
    esc=html.escape
    for d in data["dimensions"]:
        assert d["id"] not in ids and d["status"] in ("bounded-local","not-demonstrated","open") and d["question"] and d["next"] and d["tests"];ids.add(d["id"])
        assert set(d["groups"])<=set(groups) and set(d["supplements"])<=set(data["supplements"]);covered.update(d["groups"]);supplement.update(d["supplements"])
        assert all((root/x).is_file() for x in d["tests"]),"Missing test pointer"
        exp=sorted({x for g in d["groups"] for x in groups[g]})
        md.append("| "+d["question"]+" | "+d["status"]+" | "+", ".join(exp+d["supplements"])+" | "+d["next"]+" |")
        exp_links=" · ".join('<a href="'+esc(x)+'.html">'+esc(x)+'</a>' for x in exp)
        tests="".join('<li><a href="https://github.com/wizzacx/outcome-lab/blob/main/'+esc(x)+'">'+esc(x)+'</a></li>' for x in d["tests"])
        blocks.append('<section class="oc-section" id="'+esc(d["id"])+'"><span class="oc-kicker">'+esc(d["status"].upper())+'</span><h2>'+esc(d["question"])+'</h2><p><b>Next acceptance:</b> '+esc(d["next"])+'</p><details><summary>Evidence and runnable tests</summary><p>'+exp_links+'</p><ul>'+tests+'</ul></details></section>')
    assert covered==set(groups),"Study scope omits architecture evidence group"
    assert supplement==set(data["supplements"]),"Study scope omits supplemental design"
    md+=["","## Runnable test registry",""]
    for d in data["dimensions"]:
        md+=["### "+d["question"],""]+["- ["+x+"]("+x+")" for x in d["tests"]]+[""]
    md+=["## Supplemental records (not formal claims)",""]+["- ["+k+"](research-design/"+k+"): "+v for k,v in data["supplements"].items()]+[""]
    page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Study scope and acceptance gates</title><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="landing.css"></head><body class="oc-landing"><header class="oc-header"><nav><a class="wordmark" href="index.html">Outcome Commons.</a><div class="navlinks"><a href="architecture.html">Architecture</a><a href="index.html">Research</a><a href="archive.html">Archive</a></div></nav></header><main class="wrap oc-wrap"><section class="hero"><span class="oc-kicker">STUDY COVERAGE</span><h1>What has been tested? What remains?</h1><p>'+esc(data["mission"])+'</p><p>'+esc(data["historical_policy"])+'</p><div class="callout">'+str(len(historic))+' historical reports · '+str(len(formal))+' versioned evidence bundles · '+str(len(data["supplements"]))+' supplemental designs. Not a completion percentage.</div></section>'+''.join(blocks)+'</main></body></html>\n'
    return "\n".join(md),page
if __name__=="__main__":
    p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument("--publish",action="store_true");g.add_argument("--check",action="store_true");a=p.parse_args()
    for name,content in zip(("STUDY_SCOPE.md","site/study-scope.html"),render()):
        path=ROOT/name
        if a.publish:path.write_text(content)
        else:assert path.read_text()==content,name
    print("All historical reports, versioned bundles, supplemental designs and test gates covered.")
