#!/usr/bin/env python3
"""AMUX sign-off: drc, extract, lvs, pvt, openlane, report. Stdlib only."""
import argparse, csv, json, os, re, shutil, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

REPO = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("stages", nargs="+", choices=["drc", "extract", "lvs", "pvt", "openlane", "report", "all"])
ap.add_argument("--config", default=str(REPO / "signoff/config.json"))
ap.add_argument("--out", default=str(REPO / "results"))
args = ap.parse_args()
CFG = json.loads(Path(args.config).read_text())
OUT = Path(args.out).resolve(); OUT.mkdir(parents=True, exist_ok=True)
CELL = CFG["cell"]
MAG = (REPO / CFG["mag"]).resolve()
SCH = (REPO / CFG["schematic"]).resolve()
EXT = OUT / "extract"
LVS_SP, PEX_SP = EXT / f"{CELL}_lvs.spice", EXT / f"{CELL}_pex.spice"

def pdk():
    root = os.environ.get("PDK_ROOT")
    if not root or not (Path(root) / "sky130A").is_dir():
        raise RuntimeError("set PDK_ROOT to the directory that contains sky130A")
    return Path(root) / "sky130A/libs.tech"

def run(cmd, log, cwd=None, stdin=None, timeout=3600):
    p = subprocess.run(cmd, cwd=cwd, input=stdin, universal_newlines=True, timeout=timeout,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    Path(log).write_text(p.stdout)
    return p.returncode, p.stdout

def status(stage, ok, detail):
    s = "PASS" if ok else "FAIL"
    (OUT / f"status_{stage}.json").write_text(json.dumps({"status": s, "detail": detail}))
    print(f"[{s}] {stage}: {detail}")

def magic(script, log, cwd):
    if not MAG.is_file():   # magic would silently create an empty cell and report 0 errors
        raise RuntimeError(f"layout not found: {MAG}")
    need = re.search(r"requires magic-([\d.]+)", (pdk() / "magic/sky130A.tech").read_text())
    have = subprocess.run(["magic", "--version"], stdout=subprocess.PIPE, universal_newlines=True).stdout.strip()
    ver = lambda v: tuple(int(x) for x in re.findall(r"\d+", v)[:3])
    if need and ver(have) < ver(need[1]):
        raise RuntimeError(f"magic {have} is older than {need[1]} required by this PDK")
    tcl = f"addpath {MAG.parent}\nload {MAG.stem}\nselect top cell\n{script}\nquit -noprompt\n"
    rc, out = run(["magic", "-dnull", "-noconsole", "-rcfile", str(pdk() / "magic/sky130A.magicrc")],
                  log, cwd=cwd, stdin=tcl)
    if rc: raise RuntimeError(f"magic exited {rc}, see {log}")
    return out

def drc():
    out = magic('puts "BBOX [box values]"\ndrc style drc(full)\ndrc on\ndrc check\ndrc catchup\n'
                'puts "DRC_COUNT [drc list count total]"\nputs "DRC_WHY [drc listall why]"',
                OUT / "drc.log", OUT)
    bb = re.search(r"^BBOX (-?\d+) (-?\d+) (-?\d+) (-?\d+)", out, re.M)
    n = re.search(r"^DRC_COUNT (\d+)", out, re.M)
    if not bb or (bb[1], bb[2]) == (bb[3], bb[4]):
        return status("drc", False, "cell is empty or did not load (see drc.log)")
    if not n: return status("drc", False, "no DRC count produced (see drc.log)")
    status("drc", n[1] == "0", f"{n[1]} violations")

def extract():
    EXT.mkdir(exist_ok=True)
    for f in (LVS_SP, PEX_SP): f.exists() and f.unlink()
    magic(f"extract all\next2spice lvs\next2spice subcircuit top on\next2spice -o {LVS_SP}\n"
          f"ext2spice cthresh 0\next2spice rthresh 0\next2spice -o {PEX_SP}", EXT / "extract.log", EXT)
    ok = all(f.is_file() and re.search(rf"^\.subckt\s+{re.escape(CELL)}\s", f.read_text(), re.M | re.I)
             for f in (LVS_SP, PEX_SP))
    status("extract", ok, "LVS and parasitic-C netlists written" if ok else f"no .subckt {CELL} in output")

def lvs():
    for f in (LVS_SP, SCH):
        if not f.is_file(): raise RuntimeError(f"missing {f}")
    rpt = OUT / "lvs_report.txt"; rpt.exists() and rpt.unlink()
    exe = shutil.which("netgen-lvs") or shutil.which("netgen")
    _, log = run([exe, "-batch", "lvs", f"{LVS_SP} {CELL}", f"{SCH} {CELL}",
                  str(pdk() / "netgen/sky130A_setup.tcl"), str(rpt)], OUT / "lvs.log", cwd=OUT)
    text = (rpt.read_text() if rpt.is_file() else "") + log
    bad = re.search(r"do not match|property errors|failed pin matching|mismatch", text, re.I)
    ok = "Circuits match uniquely" in text and not bad
    status("lvs", ok, "circuits match uniquely" if ok else "not clean, see lvs_report.txt")

# ---------- PVT ----------
ALIASES = {"in0": "i0 in0 a a0 d0 vin0 inp0 v1", "in1": "i1 in1 b a1 d1 vin1 inp1 v2",
           "out": "y out vout z x", "sel": "s sel select", "selb": "sb selb sel_b select_bar s_bar sel_bar",
           "vdd": "vdd vpwr vpb vdd3v3 vccd vcc", "vss": "vss vgnd vnb gnd vssd vssa"}

def ports(netlist):
    text = re.sub(r"\n\+", " ", Path(netlist).read_text())
    m = re.search(rf"^\.subckt\s+{re.escape(CELL)}\s+(.*)$", text, re.M | re.I)
    if not m: raise RuntimeError(f"no .subckt {CELL} in {netlist}")
    names = [t for t in m[1].split() if "=" not in t]
    user = {k.lower(): v for k, v in CFG["ports"].items()}
    roles = []
    for n in names:
        key = n.lower().rstrip("!")
        role = user.get(key) or next((r for r, a in ALIASES.items() if key in a.split()), None)
        if not role: raise RuntimeError(f'unknown port "{n}": add it under "ports" in config.json')
        roles.append(role)
    missing = {"in0", "in1", "out", "sel", "vdd", "vss"} - set(roles)
    if missing: raise RuntimeError(f"ports not mapped: {sorted(missing)} (netlist has {names})")
    return roles

def deck(netlist, corner, vdd, temp, sources, control):
    nodes = {"vdd": "vdd", "vss": "0"}
    inst = " ".join(nodes.get(r, r) for r in ports(netlist))
    return f"""* auto-generated
.lib "{pdk() / 'ngspice/sky130.lib.spice'}" {corner}
.include "{netlist}"
.temp {temp}
Vdd vdd 0 {vdd}
{sources}
Xdut {inst} {CELL}
Cl out 0 {CFG['cload']}
.control
{control}
quit
.endc
.end
"""

def sim(name, text, wd):
    f = wd / f"{name}.spice"; f.write_text(text)
    _, out = run(["ngspice", "-b", f.name], wd / f"{name}.log", cwd=wd, timeout=900)
    return out

def pulse(v): return f"PULSE(0 {v} 5n 100p 100p 20n 40n)"

def one_point(netlist, corner, vdd, temp, wd):
    wd.mkdir(parents=True, exist_ok=True)
    (wd / ".spiceinit").write_text("set ngbehavior=hsa\nset ng_nomodcheck\n")
    sel_of = {"in0": 0, "in1": vdd} if CFG["sel0_input"] == "in0" else {"in0": vdd, "in1": 0}
    res = {}
    # DC transfer: selected input swept, the other held at the opposite level
    ctl, want = [], {}
    for ch, other in (("in0", "in1"), ("in1", "in0")):
        for i, frac in enumerate((0, .1, .25, .5, .75, .9, 1)):
            v, key = round(frac * vdd, 4), f"{ch}_{i}"; want[key] = v
            ctl += [f"alter v{ch} dc = {v}", f"alter v{other} dc = {round(vdd - v, 4)}",
                    f"alter vsel dc = {sel_of[ch]}", f"alter vselb dc = {round(vdd - sel_of[ch], 4)}",
                    "op", "let r = v(out)", f"echo RES {key} $&r"]
    src = "Vin0 in0 0 0\nVin1 in1 0 0\nVsel sel 0 0\nVselb selb 0 0"
    out = sim("dc", deck(netlist, corner, vdd, temp, src, "\n".join(ctl)), wd)
    got = {k: float(v) for k, v in re.findall(r"^RES (\S+) (\S+)", out, re.M)}
    if set(got) == set(want):
        res["error_mv"] = max(abs(got[k] - want[k]) for k in want) * 1000
    lo, mid, hi = .1 * vdd, .5 * vdd, .9 * vdd
    def meas(n, a, av, ae, b, bv, be):
        return f"meas tran {n} trig v({a}) val={av} {ae}=1 targ v({b}) val={bv} {be}=1"
    def edges():
        return [meas("tr", "out", lo, "rise", "out", hi, "rise"), meas("tf", "out", hi, "fall", "out", lo, "fall")]
    tran = {}
    for ch, other in (("in0", "in1"), ("in1", "in0")):
        s = sel_of[ch]
        src = f"V{ch} {ch} 0 {pulse(vdd)}\nV{other} {other} 0 0\nVsel sel 0 {s}\nVselb selb 0 {vdd - s}"
        tran[ch] = (src, [meas("tplh", ch, mid, "rise", "out", mid, "rise"),
                          meas("tphl", ch, mid, "fall", "out", mid, "fall")] + edges())
    # select switching: the input picked when sel=vdd is high, so out follows sel
    a, b = (("in0", "in1") if sel_of["in0"] == 0 else ("in1", "in0"))
    src = (f"V{a} {a} 0 0\nV{b} {b} 0 {vdd}\nVsel sel 0 {pulse(vdd)}\n"
           f"Vselb selb 0 PULSE({vdd} 0 5n 100p 100p 20n 40n)")
    tran["sel"] = (src, [meas("tplh", "sel", mid, "rise", "out", mid, "rise"),
                         meas("tphl", "sel", mid, "fall", "out", mid, "fall")] + edges())
    for name, (src, ms) in tran.items():
        out = sim(name, deck(netlist, corner, vdd, temp, src, "tran 20p 45n\n" + "\n".join(ms)), wd)
        for k, v in re.findall(r"^\s*(tplh|tphl|tr|tf)\s*=\s*([-+\d.eE]+)", out, re.M):
            res[f"{name}_{k}_ns"] = float(v) * 1e9
    return res

COLS = ["error_mv"] + [f"{n}_{k}_ns" for n in ("in0", "in1", "sel") for k in ("tplh", "tphl", "tr", "tf")]

def limit(col):
    if col == "error_mv": return CFG["acc_limit_mv"]
    return CFG["delay_limit_ns"] if "_tp" in col else CFG["edge_limit_ns"]

def pvt():
    sets = [(n, p) for n, p in (("prelayout", SCH), ("postlayout", PEX_SP)) if p.is_file()]
    if not sets: raise RuntimeError("no netlist: provide the schematic and/or run extract")
    def job(j):
        label, net, c, v, t = j
        r = one_point(net, c, v, t, OUT / "sim" / label / f"{c}_{v}V_{t}C")
        bad = [k for k in COLS if k not in r or not 0 <= r[k] <= limit(k)]
        res = "FAIL:" + ";".join(bad) if bad else "PASS"
        print(label, c, v, t, res, flush=True)
        return {"netlist": label, "corner": c, "vdd": v, "temp": t,
                **{k: (f"{r[k]:.4f}" if k in r else "MISSING") for k in COLS}, "result": res}
    jobs = [(l, n, c, v, t) for l, n in sets for c in CFG["corners"] for v in CFG["vdd"] for t in CFG["temps"]]
    with ThreadPoolExecutor(os.cpu_count()) as ex:
        rows = list(ex.map(job, jobs))
    with open(OUT / "pvt_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    md = ["# Worst-case PVT (largest value = worst)", ""]
    for label, _ in sets:
        md += [f"## {label}", "", "| Parameter | Worst | Corner | VDD (V) | Temp (C) | Limit |", "|---|---|---|---|---|---|"]
        for k in COLS:
            have = [r for r in rows if r["netlist"] == label and r[k] != "MISSING"]
            if not have: md.append(f"| {k} | MISSING | | | | {limit(k)} |"); continue
            w = max(have, key=lambda r: float(r[k]))
            md.append(f"| {k} | {w[k]} | {w['corner']} | {w['vdd']} | {w['temp']} | {limit(k)} |")
        md.append("")
    nom = {r["netlist"]: r for r in rows if r["corner"] == "tt" and r["vdd"] == 3.3 and r["temp"] == 27}
    if len(nom) == 2:
        md += ["## Nominal (tt, 3.3 V, 27 C): pre vs post layout", "", "| Parameter | Pre | Post |", "|---|---|---|"]
        md += [f"| {k} | {nom['prelayout'][k]} | {nom['postlayout'][k]} |" for k in COLS]
    (OUT / "pvt_summary.md").write_text("\n".join(md) + "\n")
    post = [r for r in rows if r["netlist"] == "postlayout"]
    fails = sum(r["result"] != "PASS" for r in rows)
    status("pvt", bool(post) and not fails,
           f"{len(rows)} points, {fails} failing" + ("" if post else ", NO post-layout netlist"))

# ---------- OpenLane 1.x ----------
def openlane():
    o = CFG["openlane"]; design = REPO / o["design_dir"]
    root = Path(os.environ.get("OPENLANE_ROOT", "/openlane"))
    if not (root / "flow.tcl").is_file(): raise RuntimeError("flow.tcl not found: run inside the OpenLane container or set OPENLANE_ROOT")
    rd = design / "runs" / o["tag"]
    rc, _ = run(["./flow.tcl", "-design", str(design), "-tag", o["tag"], "-overwrite"], OUT / "openlane.log", cwd=root, timeout=14400)
    metrics = rd / "reports/metrics.csv"
    if rc or not metrics.is_file(): return status("openlane", False, f"flow exit {rc}, see openlane.log")
    shutil.copy(metrics, OUT / "openlane_metrics.csv")
    m = next(csv.DictReader(metrics.open()))
    def zero(k):
        try: return float(m[k]) == 0
        except (KeyError, ValueError): return False
    checks = {"flow completed": "completed" in m.get("flow_status", ""),
              "magic DRC 0": zero("Magic_violations"), "LVS 0": zero("lvs_total_errors"),
              "final GDS": any(rd.glob("results/final/gds/*.gds")),
              "macro in DEF": any(o["macro"] in p.read_text() for p in rd.glob("results/final/def/*.def"))}
    bad = [k for k, v in checks.items() if not v]
    status("openlane", not bad, "failed: " + ", ".join(bad) if bad else "all checks passed")
    try: wns, tns = float(m["wns"]), float(m["tns"])
    except (KeyError, ValueError): return status("sta", False, "wns/tns not found in metrics.csv")
    viol = [p.name for p in rd.glob("reports/**/*sta*.rpt") if "VIOLATED" in p.read_text()]
    status("sta", wns >= 0 and tns >= 0 and not viol, f"wns={wns} tns={tns} reports_with_violations={viol}")

def report():
    md = ["# Final sign-off", "", "| Check | Result | Detail |", "|---|---|---|"]
    ok = True
    for s in ["drc", "extract", "lvs", "pvt", "openlane", "sta"]:
        f = OUT / f"status_{s}.json"
        d = json.loads(f.read_text()) if f.is_file() else {"status": "NOT RUN", "detail": ""}
        md.append(f"| {s} | {d['status']} | {d['detail']} |")
        if s != "sta" or d["status"] != "NOT RUN": ok &= d["status"] == "PASS"
    md += ["", f"**Overall: {'PASS' if ok else 'FAIL / INCOMPLETE'}**"]
    (OUT / "SIGNOFF.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
    return ok

stages = ["drc", "extract", "lvs", "pvt", "openlane", "report"] if "all" in args.stages else args.stages
code = 0
for s in stages:
    if s == "report":
        code = 0 if report() else 1; continue
    for name in ([s] if s != "openlane" else ["openlane", "sta"]):
        p = OUT / f"status_{name}.json"; p.exists() and p.unlink()   # never keep a stale PASS
    try: globals()[s]()
    except Exception as e:
        status(s, False, str(e)); code = 1
    f = OUT / f"status_{s}.json"
    if f.is_file() and json.loads(f.read_text())["status"] == "FAIL": code = 1
sys.exit(code)
