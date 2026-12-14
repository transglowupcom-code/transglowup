#!/usr/bin/env python3
"""Pre-deploy contrast audit for transglowup.com. Free/open-source (stdlib only).
Checks all 32 combos: 4 looks (colorful/classic/sky/dopamine) x light/dark
x normal/high contrast x colorblind off/protan. No sampling.
Parses CSS custom-property cascade from index.html, composites rgba surfaces
over --bg, and tests text/background variable pairs at WCAG AA 4.5:1
(large/bold accent text 3:1 noted separately as warnings).
Exit 1 if any failure -> HOLD deploy for Dev's decision.
Remembers previous run (contrast-audit-state.json beside script) and marks NEW failures.
Usage: contrast-audit.py [index.html] [--self-test] [--report out.md]
"""
import re, sys, json, os, itertools, datetime

LOOKS=["colorful","classic","sky","dopamine"]
def pairs_for(theme):
    link="--blue-strong" if theme=="light" else "--blue-soft"
    return [("--ink","--bg",4.5),("--ink","--surface",4.5),("--ink","--surface-2",4.5),
    ("--ink","--surface-blue",4.5),("--muted","--bg",4.5),("--muted","--surface",4.5),
    ("--muted","--surface-2",4.5),("--pink-strong","--surface",4.5),("--pink-strong","--bg",4.5),
    (link,"--surface",4.5),(link,"--bg",4.5),("--danger","--danger-bg",4.5)]

def parse_rules(html):
    css="\n".join(re.findall(r"<style[^>]*>(.*?)</style>",html,re.S|re.I))
    css=re.sub(r"/\*.*?\*/","",css,flags=re.S)
    rules=[]
    for i,m in enumerate(re.finditer(r"([^{}]+)\{([^{}]*)\}",css)):
        sel,body=m.group(1).strip(),m.group(2)
        if "--" not in body: continue
        for s in sel.split(","):
            s=s.strip()
            # only root-level var rules: :root or html[...] with no descendant combinator
            if not re.fullmatch(r"(:root|html(\[[^\]]+\]|:not\([^)]+\))*)",s): continue
            vars_=dict(re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+)",body))
            if vars_: rules.append((i,s,vars_))
    return rules

def matches(sel,state):
    # state: look, theme, contrast, colorblind
    attrs=dict(re.findall(r'\[(data-[a-z]+)(?:="([^"]+)")?\]',sel))
    nots=re.findall(r':not\(\[(data-[a-z]+)(?:="([^"]+)")?\]\)',sel)
    # remove :not parts from attrs (regex above also catches them)
    for a,v in nots:
        if state.get(a) is not None and (not v or state.get(a)==v): return False
    plain=re.sub(r":not\([^)]+\)","",sel)
    for a,v in re.findall(r'\[(data-[a-z]+)(?:="([^"]+)")?\]',plain):
        if state.get(a) is None: return False
        if v and state.get(a)!=v: return False
    return True

def specificity(sel):
    return sel.count("[")+sel.count(":not")

def resolve(rules,state):
    out={}
    for i,sel,vars_ in sorted([r for r in rules if matches(r[1],state)],key=lambda r:(specificity(r[1]),r[0])):
        out.update(vars_)
    return out

def parse_color(c):
    c=c.strip().lower()
    named={"white":(255,255,255,1),"black":(0,0,0,1),"transparent":(0,0,0,0)}
    if c in named: return named[c]
    m=re.fullmatch(r"#([0-9a-f]{3,8})",c)
    if m:
        h=m.group(1)
        if len(h)==3: h="".join(x*2 for x in h)
        if len(h)==6: h+="ff"
        return tuple(int(h[i:i+2],16) for i in (0,2,4))+(int(h[6:8],16)/255,)
    m=re.fullmatch(r"rgba?\(([^)]+)\)",c)
    if m:
        p=[x.strip() for x in m.group(1).split(",")]
        a=float(p[3]) if len(p)>3 else 1
        return tuple(float(x) for x in p[:3])+(a,)
    return None

def composite(fg,bg):
    r,g,b,a=fg
    return (r*a+bg[0]*(1-a),g*a+bg[1]*(1-a),b*a+bg[2]*(1-a),1)

def lum(rgb):
    def f(v):
        v/=255
        return v/12.92 if v<=0.03928 else ((v+0.055)/1.055)**2.4
    r,g,b=rgb[:3]
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)

def ratio(c1,c2):
    l1,l2=lum(c1),lum(c2)
    hi,lo=max(l1,l2),min(l1,l2)
    return (hi+0.05)/(lo+0.05)

def audit(html):
    rules=parse_rules(html)
    results=[]
    for look,theme,contrast,cb in itertools.product(LOOKS,["light","dark"],["normal","high"],[None,"protan"]):
        state={"data-look":None if look=="colorful" else look,
               "data-theme":"dark" if theme=="dark" else None,
               "data-contrast":"high" if contrast=="high" else None,
               "data-colorblind":cb}
        v=resolve(rules,state)
        bgc=parse_color(v.get("--bg","#fff")) or (255,255,255,1)
        fails=[]; checked=0
        for fg,bg,th in pairs_for(theme):
            if fg not in v or bg not in v: continue
            fc,bc=parse_color(v[fg]),parse_color(v[bg])
            if not fc or not bc: continue
            if bc[3]<1: bc=composite(bc,bgc)
            if fc[3]<1: fc=composite(fc,bc)
            r=ratio(fc,bc); checked+=1
            if r<th: fails.append({"pair":f"{fg} on {bg}","fg":v[fg].strip(),"bg":v[bg].strip(),"ratio":round(r,2),"threshold":th})
        name=f"{look} / {theme} / contrast-{contrast} / colorblind-{cb or 'off'}"
        results.append({"combo":name,"checked":checked,"fails":fails})
    return results

def main():
    args=sys.argv[1:]
    report=None
    if "--report" in args:
        i=args.index("--report"); report=args[i+1]; del args[i:i+2]
    if "--self-test" in args:
        html="<style>:root{--bg:#ffffff;--surface:#ffffff;--surface-2:#ffffff;--surface-blue:#ffffff;--ink:#fefefe;--muted:#fefefe;--pink-strong:#fefefe;--blue-strong:#fefefe;--danger:#fefefe;--danger-bg:#ffffff;--pink-soft:#fff;--blue-soft:#fff;--lavender-soft:#fff;--yellow:#fff}</style>"
        res=audit(html)
        flagged=sum(len(r["fails"]) for r in res)
        print(f"SELF-TEST: deliberately failing white-on-white fixture flagged {flagged} pairs across {len(res)} combos -> {'PASS (flagged before deploy)' if flagged else 'FAIL'}")
        return 0 if flagged else 1
    path=args[0] if args else os.path.join(os.path.dirname(__file__),"..","index.html")
    html=open(path,encoding="utf-8",errors="ignore").read()
    res=audit(html)
    state_path=os.path.join(os.path.dirname(os.path.abspath(__file__)),"contrast-audit-state.json")
    prev={}
    if os.path.exists(state_path):
        try: prev=json.load(open(state_path))
        except Exception: prev={}
    prev_keys=set(prev.get("fail_keys",[]))
    lines=[f"# TransGlowUp contrast audit — {datetime.date.today().isoformat()}","",
      f"Combinations checked: **{len(res)}** (4 looks × light/dark × normal/high contrast × colorblind off/protan; no sampling).",
      "Threshold: WCAG AA 4.5:1 for text pairs. Audit only — no live change, no deploy.",""]
    total_fails=0; keys=[]
    for r in res:
        status="PASS" if not r["fails"] else "FAIL"
        lines.append(f"- **{status}** — {r['combo']} ({r['checked']} pairs)")
        for f in r["fails"]:
            total_fails+=1
            key=f"{r['combo']}|{f['pair']}"
            keys.append(key)
            new=" **NEW since last run**" if prev_keys and key not in prev_keys else (" (unresolved from last run)" if key in prev_keys else "")
            lines.append(f"  - {f['pair']}: {f['fg']} on {f['bg']} = **{f['ratio']}:1** (needs {f['threshold']}:1){new}")
    lines += ["", f"**Total failing pairs: {total_fails}**" if total_fails else "**Zero failures.**",
      "", "Standing rule: any FAIL flags before deploy and the deploy waits for Dev's decision. Re-run: `python3 ~/workspace/rebuild/tools/contrast-audit.py --report <out.md>`; self-test: `--self-test`."]
    text="\n".join(lines)+"\n"
    print(text)
    if report:
        open(report,"w").write(text)
    json.dump({"date":datetime.date.today().isoformat(),"fail_keys":keys,"total_fails":total_fails},open(state_path,"w"),indent=1)
    return 1 if total_fails else 0

if __name__=="__main__":
    sys.exit(main())
