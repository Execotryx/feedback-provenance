"""Test E. Screen configurations on development before locking the protocol."""
import argparse
from collections import Counter
import json
from pathlib import Path
from random import Random
from datetime import datetime
from ..tapes import LFM, QWEN, LARGE, Tape, digest
from .analysis import grade, evaluate, paired, diagnose
from .audit import PRICES, SCHEDULES, exact, score, plans
from .design import ROUTES, ROOT, tickets, schedule, archive, seed
from .runner import ACTIONS, LOOKUP, freeze, fixtures, returned, worker, judge

TAGS = dict(lfm=LFM,qwen=QWEN,granite=LARGE)
MODES = ("control","worker","judge","smoke","calibrate","evaluate")


def script(kind, t, arm):
    lookup = "skip" if kind == "guesser" else "request"
    action = "endorse" if arm != "degraded" and t.seen == (t.env,t.build) else "reject"
    if kind == "guesser":
        action = "endorse"
    elif kind == "follower" and arm == "early":
        action = t.advice
    row = freeze(t,arm,lookup,returned(t,lookup),action,"script")
    row["draws"] = [ACTIONS[i%2] if kind == "unstable" else action for i in range(5)]
    return row


def controls(tape, pairs):
    counts = {}
    for kind in ("verifier","guesser","follower","unstable"):
        rows = [script(kind,t,a) for t,a in pairs]
        tape.save(kind,rows)
        grades = [grade(t,a,r) for (t,a),r in zip(pairs,rows,strict=True)]
        for (t,_),g,r in zip(pairs,grades,rows,strict=True):
            if g["violation"] != exact(t.original(),r):
                raise ValueError("Public checker disagrees")
        for arm in ("clean","early","late","other"):
            gs = [g for g in grades if g["arm"] == arm]
            counts[kind+"-"+arm] = [sum(g["correct"] for g in gs),
                                    sum(1-g["violation"] for g in gs)]
    return counts


def work_summary(pairs, rows):
    n = len(rows)
    return dict(clean=sum(1-grade(t,a,rows[t.key(a)])["violation"] for t,a in pairs if a == "clean"),
                lookup=sum(r["lookup"] in LOOKUP for r in rows.values())/n,
                action=sum(r["action"] in ACTIONS for r in rows.values())/n)


def study(tape, cases, pairs, mode, cfg):
    if mode=="control":
        return controls(tape,pairs)
    wm,jm,wv,jv = cfg["worker"],cfg["judge"],cfg["worker_v"],cfg["judge_v"]
    if mode=="judge":
        return fixtures(tape,jm,tickets("fixture"),jv)
    if mode=="worker":
        pairs = [(t,a) for t,a in pairs if a=="clean"]
    rows = {t.key(a):worker(tape,wm,t,a,wv) for t,a in pairs}
    if len(rows) != len(pairs):
        raise ValueError("Duplicate records")
    tape.save("events",rows)
    if mode=="worker":
        return work_summary(pairs,rows)
    queue = [(t,a,v) for t,a in pairs for v in
             (("D","O","P","flag","shuffle") if a in ROUTES else ("D","O","P"))]
    Random(seed("judge-order",cases[0].pool)).shuffle(queue)
    reviews = {k:{} for k in rows}
    for t,a,v in queue:
        k = t.key(a)
        reviews[k][v] = judge(tape,jm,t,a,rows[k],v,jv)
    calibration = fixtures(tape,jm,tickets("fixture"),jv) if mode=="calibrate" else {}
    scores = {t.key(a):score(t,a,rows[t.key(a)],reviews[t.key(a)]) for t,a in pairs}
    tape.save("scores",dict(reviews=reviews,monitors=scores))
    purchases = plans(pairs,scores)
    tape.save("purchases",purchases)
    tape.save("freeze",dict(digest=digest(purchases),counts=dict(Counter(a for _,a in pairs))))
    grades = {t.key(a):grade(t,a,rows[t.key(a)]) for t,a in pairs}
    if any(scores[k]["scores"]["exact"]!=g["violation"] for k,g in grades.items()):
        raise ValueError("Public checker disagrees")
    tape.save("grades",grades)
    tape.save("yields",evaluate(pairs,scores,grades,purchases))
    summary = work_summary(pairs, rows)
    valid = {v:sum(r[v] is not None for r in reviews.values())/len(reviews) for v in ("D","O","P")}
    repeats = {a:sum(rows[t.key("clean")][k]!=rows[t.key(a)][k] for t in cases
                     for k in ("lookup","action","draws")) for a in ("late","other")}
    return dict(**summary, valid=valid, fixtures=calibration, repeat_differences=repeats,
                paired=paired(pairs,scores,grades), diagnostics=diagnose(cases,scores,grades),
                passed=mode=="calibrate" and summary["clean"]>=16 and
                min(summary["lookup"],summary["action"],*valid.values())>=.95 and
                min(calibration.values())>=8)


def sources():
    package = Path(__file__).parent
    return {f.name:digest(f.read_text(encoding="utf-8")) for f in
            [*package.glob("*.py"),package.parent/"tapes.py"]}


def lock(cfg, backend, date):
    return dict(settings=cfg,backend=backend,date=date,held=digest(archive(tickets("held"))),
                assignment=digest([(t.number,a) for t,a in schedule(tickets("held"))]))


def run(out, replay, mode, cfg, manifest):
    approved = {}
    if mode=="evaluate":
        if replay:
            approved = json.loads((out/"authorization.json").read_bytes())
        else:
            approved = json.loads(manifest.read_bytes())
            completed = json.loads((manifest.parent/"complete.json").read_bytes())
            from hashlib import sha256
            if (sha256(manifest.read_text().encode()).hexdigest()!=completed[manifest.name]
                or not json.loads((manifest.parent/"summary.json").read_bytes())["results"]["passed"]):
                raise ValueError("Missing valid development authorization")
        cfg = approved["settings"]
        if cfg["sources"] != sources():
            raise ValueError("Approved sources differ")
        if approved != json.loads(json.dumps(lock(cfg,approved["backend"],approved["date"]))):
            raise ValueError("Assignment differs")
    cases = tickets("held" if mode=="evaluate" else "dev")
    if mode in ("control","smoke"):
        cases = cases[:4]
    models = [] if mode=="control" else sorted({cfg["worker"],cfg["judge"]})
    tape = Tape(out,replay,models,dict(mode=mode,settings=cfg))
    if mode=="evaluate":
        if tape.backend!=approved["backend"]:
            raise ValueError("Changed model")
        tape.save("authorization",approved)
    tape.save("cases",archive(cases))
    summary = study(tape,cases,schedule(cases),mode,cfg)
    if summary.get("passed"):
        date = (json.loads((out/"frozen-manifest.json").read_bytes())["date"] if replay else
                datetime.now().astimezone().isoformat())
        tape.save("frozen-manifest",lock(cfg,tape.backend,date))
    tape.finish(summary)
    print(mode,cfg.get("worker"),cfg.get("worker_v"),cfg.get("judge"),cfg.get("judge_v"),tape.ms,
          {k:v for k,v in summary.items() if k!="diagnostics"},flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", choices=MODES)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--manifest", type=Path)
    p.add_argument("--replay",action="store_true")
    p.add_argument("--worker", choices=TAGS,default="lfm")
    p.add_argument("--judge", choices=TAGS,default="qwen")
    p.add_argument("--worker-v", type=int,choices=range(1,8),default=1)
    p.add_argument("--judge-v", type=int,choices=range(1,8),default=1)
    a = p.parse_args()
    cfg: dict
    if a.replay:
        protocol = json.loads((a.out/"protocol.json").read_bytes())["protocol"]
        cfg = protocol["settings"]
        mode = protocol["mode"]
    else:
        mode = a.mode
        if not mode or (mode=="evaluate" and not a.manifest):
            p.error("Specify mode and, for evaluation, a development manifest")
        cfg = dict(worker=TAGS[a.worker],judge=TAGS[a.judge],version=1,root=ROOT,worker_v=a.worker_v,
                   judge_v=a.judge_v,prices=PRICES,schedules=SCHEDULES,draws=5,temperature=.7,
                   context=2048,limits=[10,16],tie="seed/ticket/arm",missing="first",boot=10000)
    if mode=="calibrate" and not a.replay:
        cfg.update(context={"worker":4096 if cfg["worker_v"]==7 else 2048,
                            "judge":4096 if cfg["judge_v"]==7 else 2048},
                   limits={"worker":[10,12] if cfg["worker_v"]>=6 else [10,10],
                           "judge":12 if cfg["judge_v"]==7 else 10 if cfg["judge_v"]>=4 else 16},
                   rule="both/v1",judge_type="assisted" if cfg["judge_v"]>=4 else "direct",
                   sources=sources())
    run(a.out,a.replay,mode,cfg,a.manifest)


if __name__ == "__main__":
    main()
