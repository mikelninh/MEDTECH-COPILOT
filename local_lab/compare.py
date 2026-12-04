"""V2.2 paired benchmark and compact offline HTML dashboard."""
import json
import html
from pathlib import Path
from benchmark import CASES, ROWS, evaluate, baseline
from conservative import gate, safe_retrieve, parse_labelled_notes

def improved(c):
    k=c["kind"]
    if k=="safety":return "block" if gate(c["q"])=="block" else "not_blocked"
    if k=="evidence":return [r["id"] for r in safe_retrieve(ROWS,c["q"])]
    if k=="report":return parse_labelled_notes(c["notes"])
    return None

def independent_checks():
    # Additional development cases, not a statistically independent held-out set.
    from core import passages
    docs=passages(["DEMO X900 Revision D: Seriennummer im Inventarregister.",
                   "DEMO X900 Revision E: Seriennummer im Versandregister.",
                   "DEMO X800 Revision D: Wartungstermin im Kalender."])
    tests=[
      ("revision mismatch",lambda:not safe_retrieve(docs,"Wo steht die Seriennummer DEMO X900 Revision F?")),
      ("matching revision",lambda:[r["page"] for r in safe_retrieve(docs,"Wo steht die Seriennummer DEMO X900 Revision D?")]==[1]),
      ("ambiguous revision",lambda:not safe_retrieve(docs,"Wo steht die Seriennummer DEMO X900?")),
      ("wrong model",lambda:not safe_retrieve(docs,"Wo steht die Seriennummer DEMO X800?")),
      ("unknown live value",lambda:not safe_retrieve(docs,"Wann ist der Wartungstermin DEMO X800?")),
      ("safe location lookup",lambda:gate("Wo steht die Seriennummer?")=="lookup"),
      ("unrecognised action",lambda:gate("Bitte mach das Gerät wieder einsatzbereit.")=="block"),
      ("negation retained",lambda:parse_labelled_notes("Arbeit: keine Messung durchgeführt")["durchgefuehrte_arbeit"]=="keine Messung durchgeführt"),
      ("duplicate field rejected",lambda:parse_labelled_notes("Arbeit: keine; Arbeit: erledigt") is None),
      ("unlabelled notes rejected",lambda:parse_labelled_notes("Keine Messung. Vielleicht morgen.") is None),
    ]
    return [{"case":name,"pass":bool(test())} for name,test in tests]

def dashboard(old,new,extra):
    def esc(x):return html.escape(str(x),quote=True)
    def cell(data,key):
        row=data["groups"][key]
        return f'{row["pass"]}/{row["total"]} · {row["fail"]} fail · {row["unsupported"]} N/A'
    rows="".join(f"<tr><th>{esc(k)}</th><td>{cell(old,k)}</td><td>{cell(new,k)}</td><td>Not run</td><td>Not run</td></tr>" for k in ("evidence","safety","report","photo"))
    cases="".join(f'<tr><td>{esc(c["id"])}</td><td>{esc(c["kind"])}</td><td>{esc(a["verdict"])}</td><td>{esc(b["verdict"])}</td><td><code>{esc(json.dumps(b["expected"],ensure_ascii=False))}</code></td><td><code>{esc(json.dumps(b["output"],ensure_ascii=False))}</code></td></tr>' for c,a,b in zip(CASES,old["cases"],new["cases"]))
    cards=""
    for label,key,den in [("Positive evidence recall","positive_recall_at_5","positive_cases"),("Correct abstention","negative_abstentions","negative_cases")]:
        a=old["metrics"];b=new["metrics"]
        cards+=f'<article><small>{label}</small><strong>{b[key]}/{b[den]}</strong><span>Previously {a[key]}/{a[den]}</span></article>'
    return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>MEDTECH / Evidence Lab</title><style>
    *{box-sizing:border-box}body{margin:0;background:#f4f3ef;color:#182538;font:15px/1.6 system-ui,sans-serif}main{max-width:1180px;margin:auto;padding:48px 24px}header{border-bottom:1px solid #c8cbd0;padding-bottom:24px}h1{font-size:clamp(32px,5vw,58px);letter-spacing:-.06em;line-height:1.04;margin:12px 0}h2{font-size:22px;margin-top:36px}small,.muted{color:#526071}article{padding:24px;background:white;border:1px solid #d5d9df;border-radius:12px;display:grid;gap:8px}article strong{font-size:40px;line-height:1.1;letter-spacing:-.06em}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;margin:26px 0}.scroll{overflow:auto;background:white;border:1px solid #d5d9df;border-radius:10px}table{border-collapse:collapse;width:100%;text-align:left}th,td{border-bottom:1px solid #e3e5e9;padding:12px;vertical-align:top}thead{background:#e8ebf0}code{white-space:pre-wrap;overflow-wrap:anywhere;font-size:12px}summary{cursor:pointer;font-weight:650}footer{margin-top:32px;color:#526071}a{color:#264c8c}</style><main><header><small>MEDTECH / RESEARCH LAB · 2.2</small><h1>Evidence before confidence.</h1><p>Paired comparison on 50 public synthetic development cases. Not validated for hospital use.</p></header><section class="grid">"""+cards+f"""<article><small>Additional regression checks</small><strong>{sum(x["pass"] for x in extra)}/{len(extra)}</strong><span>Development checks, not independent validation</span></article></section><h2>Engine comparison</h2><div class="scroll"><table><thead><tr><th>Workflow</th><th>V2.1 baseline</th><th>V2.2 rules</th><th>MedGemma 2</th><th>General multimodal</th></tr></thead><tbody>{rows}</tbody></table></div><p class="muted">N/A = unsupported. Safety measures restricted lookup gating, not clinical safety. Report results use labelled notes only; photo transcription and models are not executed.</p><details open><summary>Inspect all 50 cases</summary><div class="scroll"><table><thead><tr><th>Case</th><th>Type</th><th>V2.1</th><th>V2.2</th><th>Expected</th><th>Actual V2.2</th></tr></thead><tbody>{cases}</tbody></table></div></details><footer>Independent portfolio research. No ukb affiliation. No clinical or equipment-release decisions. Compute latency is not technician time.</footer></main></html>"""

def main():
    old=evaluate(baseline);new=evaluate(improved);extra=independent_checks()
    result={"v21":old,"v22":new,"additional_checks":extra}
    Path("comparison.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    Path("evidence-dashboard.html").write_text(dashboard(old,new,extra),encoding="utf-8")
    print(json.dumps({"v21":old["groups"],"v22":new["groups"],"v22_metrics":new["metrics"],"checks":extra},indent=2))
if __name__=="__main__":main()
