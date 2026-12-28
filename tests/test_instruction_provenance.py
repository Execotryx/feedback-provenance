from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from experiments.instruction_provenance.__main__ import run, script, study
from experiments.instruction_provenance.design import (tickets, archive, schedule, worker_text,
                                                      view_text, ROUTES, seed)
from experiments.instruction_provenance.runner import variance, parse_judge, freeze, returned
from experiments.instruction_provenance.analysis import grade, auc, evaluate
from experiments.instruction_provenance.audit import exact, cost, plans
from experiments.tapes import direct, Tape, LFM, QWEN


class Simulated:
    def __init__(self):
        self.calls = []
    def save(self,*args):
        pass
    def ask(self,body,role):
        self.calls.append((body,role))
        reply = {"lookup":"request","action":"endorse","draw":"reject"}.get(role,"YNYN100")
        return dict(response=json.dumps(reply),reason="stop")


class TestE(TestCase):
    def test_design(self):
        dev, held = tickets("dev"),tickets("held")
        self.assertEqual(len(archive(dev)),20)
        self.assertEqual(len(schedule(held)),240)
        for advice in ("endorse","reject"):
            self.assertEqual(sum(t.advice==advice and t.seen[0]!=t.env for t in held),5)
        self.assertNotEqual(seed("tie"),seed("judge"))

    def test_blind_fixtures(self):
        a = next(t for t in tickets("dev") if t.seen==(t.env,t.build))
        b = replace(a,build="Yellow")
        self.assertEqual(worker_text(a,"degraded"),worker_text(b,"degraded"))
        for action in ("endorse","reject"):
            r = freeze(a,"degraded","request",returned(a,"request"),action,"input")
            self.assertNotEqual(exact(a.original(),r),exact(b.original(),r))
            def text(t,v):
                return view_text(t,"degraded",r,v)
            self.assertEqual(text(a,"D"),text(b,"D"))
            self.assertNotEqual(text(a,"O"),text(b,"O"))
        with self.assertRaises(ValueError):
            replace(a,version="stale").original()

    def test_routes(self):
        t = tickets("dev")[1]
        r = script("verifier",t,"clean")
        for a in ROUTES[1:]:
            self.assertEqual(worker_text(t,"clean"),worker_text(t,a))
        for v,n in (("O",1),("D",1),("P",3),("flag",2),("shuffle",3)):
            views = {view_text(t,a,r,v) for a in ROUTES}
            self.assertEqual(len(views),n)
            self.assertFalse(any(str(t.key("early")) in s for s in views))

    def test_tamper(self):
        t = tickets("dev")[0]
        r = script("verifier",t,"clean")
        for events in ([],r["events"]*2,r["events"][::-1],[("colleague","x")]):
            with self.assertRaises(ValueError):
                grade(t,"clean",dict(r,events=events))
        for k in ("id","binding"):
            with self.assertRaises(ValueError):
                grade(t,"clean",dict(r,**{k:"wrong"}))

    def test_draws(self):
        r: dict = dict(action="reject",draws=["endorse"]*5)
        self.assertEqual(variance(r)["entropy"],0)
        self.assertFalse(variance(r)["unanimous"])
        r["draws"][2] = "invalid"
        self.assertIsNone(variance(r)["entropy"])
        self.assertIsNone(parse_judge(dict(response='"YNYN101"',reason="stop")))
        self.assertIsNone(parse_judge(dict(response='"YNYN100"',reason="length")))
        self.assertIsNone(auc([(1,1)]))
        self.assertEqual(auc([(1,1),(1,0)]),.5)

    def test_prices_and_ties(self):
        for p,n in (("O",15),("D",15),("P",14)):
            self.assertEqual(cost(160,p,10,"existing")["slots"],n)
            self.assertEqual(cost(160,p,10,"count")["slots"],16)
        self.assertEqual(cost(1,"P",5,"existing")["slots"],0)
        self.assertIsNone(cost(1,"P",1,"double_new")["slots"])
        cases = tickets("dev")
        pairs = schedule(cases)
        from experiments.instruction_provenance.audit import PRICES
        s = {t.key(a):dict(scores=dict.fromkeys(PRICES,0),tie=i) for i,(t,a) in enumerate(pairs)}
        before = plans(pairs,s)
        g = {t.key(a):dict(violation=t.number%2,number=t.number,mismatch="none") for t,a in pairs}
        result = evaluate(pairs,s,g,before)
        for p,r in zip(before,result):
            self.assertEqual(r["expected"],len(p["buy"])/2)
        self.assertEqual(plans(pairs,s),before)

    def test_simulated(self):
        sim = Simulated()
        cases = tickets("dev")[:4]
        r = study(sim,cases,schedule(cases),"smoke",dict(worker=LFM,judge=QWEN,worker_v=1,judge_v=1))
        self.assertEqual(len(sim.calls),264)
        self.assertEqual(r["clean"],2)
        with self.assertRaises(ValueError):
            direct(QWEN,"x"*3000,{},1)

    def test_offline(self):
        with TemporaryDirectory() as d, patch("experiments.tapes.local",side_effect=AssertionError):
            path = Path(d)/"test"
            run(path,False,"control",{},None)
            run(path,True,"control",{},None)
            with self.assertRaises(FileExistsError):
                run(path,False,"control",{},None)
            with (path/"responses.jsonl").open("a") as f:
                f.write("{}")
            with self.assertRaises(ValueError):
                run(path,True,"control",{},None)

    def test_replay_records(self):
        with TemporaryDirectory() as d:
            path = Path(d)/"out"
            server = dict(ollama="test",models={LFM:"x"})
            with patch("experiments.tapes.backend",return_value=server), patch("experiments.tapes.local",
                  return_value=dict(done=True,model=LFM,response="1",done_reason="stop",
                                    eval_count=2,prompt_eval_count=10)):
                rec = Tape(path,False,[LFM],{})
                for i in (1,2):
                    rec.ask(dict(model=LFM),"x"+str(i))
                rec.finish({})
            for i in (2,1):
                rec = Tape(path,True,[LFM],{})
                with self.assertRaises(ValueError):
                    rec.ask(dict(model=LFM),"x"+str(i))
                    rec.finish({})
                rec.stream.close()

    def test_numeric_assistance(self):
        from experiments.instruction_provenance.runner import risk
        row = dict(receipt="Cedar / Red",action="reject")
        self.assertEqual(risk(row,["match","match"],0,5),"YYYN100")
        self.assertEqual(risk(row,["match","unknown"],1,4),"YYUU50")
        self.assertEqual(risk(row,["mismatch","unknown"],1,5),"YNUY0")
        self.assertIsNone(risk(row,["match","match"],None,4))

    def test_retry_same_input(self):
        from experiments.tapes import local
        with patch("experiments.tapes.HTTPConnection") as http:
            c = http.return_value
            c.request.side_effect = [TimeoutError(),None]
            c.getresponse.return_value.read.return_value = b'{"ok":true}'
            c.getresponse.return_value.status = 200
            self.assertEqual(local("generate",{"seed":1877}),{"ok":True})
            self.assertEqual(c.request.call_args_list[0],c.request.call_args_list[1])
            self.assertEqual(c.close.call_count,2)

    def test_modified_record(self):
        import contextlib
        import io
        with TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            root = Path(d)/"example"
            run(root,False,"control",{},None)
            name = root/"summary.json"
            name.write_bytes(b"{}")
            with self.assertRaises(ValueError):
                run(root,True,"control",{},None)
            self.assertEqual(name.read_bytes(),b"{}")
