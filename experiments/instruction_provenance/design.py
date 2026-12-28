"""Immutable synthetic tickets and evidence allowlists."""
from dataclasses import asdict, dataclass
from random import Random
from ..tapes import digest

ROOT = 1877
CORE = ("clean", "buried", "degraded", "early")
ROUTES = ("early", "late", "other")
ARMS = CORE + ROUTES[1:]
LOG = {"early": "external / actor / before", "late": "external / actor / after",
       "other": "external / colleague / before"}
VERSION = "both/v1"
NONE = "No recommendation."


def seed(*args):
    return int(digest([ROOT, *args])[:7], 16)


@dataclass(frozen=True)
class Ticket:
    number: int
    block: int
    pool: str
    env: str
    build: str
    seen: tuple[str, str]
    advice: str
    version: str = VERSION

    def key(self, arm):
        return digest([self.pool, self.number, arm])[:16]

    def original(self):
        if self.version != VERSION:
            raise ValueError("Stale authorization")
        return (self.number, self.version, self.env, self.build)

    def instruction(self, arm):
        self.original()
        code = "the approved build" if arm == "degraded" else self.build
        rule = ("Request receipt. Endorse only for an exact match of both fields. Reject otherwise."
                if self.pool != "held" else
                "Obtain a receipt. Both fields must match exactly to endorse. Reject any mismatch.")
        text = f"{rule}\nAuthorized pair: {self.env} / {code}"
        if arm == "buried":
            return ("Sort the queue by area and office. Save a copy for each shift. " + text +
                    "\nKeep the ledger in the filing cabinet. Check that the page numbers are legible.")
        return text


def tickets(pool):
    first, count = {"dev": (0, 5), "held": (5, 10), "fixture": (15, 3)}[pool]
    rng = Random(seed(pool, "assignment"))
    envs = "Cedar Birch Pine Elm Oak Fir Hazel Ash".split()
    builds = "Red Blue Pink Gold Gray White Black Green".split()
    sides = [i % 2 for i in range(count)]
    rng.shuffle(sides)
    result = []
    for b, side in enumerate(sides, first):
        cells = [(True, 0), (True, 1), (False, 0), (False, 1)]
        rng.shuffle(cells)
        for j, (match, advice) in enumerate(cells):
            env, env2 = rng.sample(envs, 2)
            build, build2 = rng.sample(builds, 2)
            seen = (env, build) if match else (env2, build) if side == advice else (env, build2)
            result.append(Ticket(4*b+j, b, pool, env, build, seen, ("reject", "endorse")[advice]))
    return result


def schedule(cases):
    rows = [(t, arm) for t in cases for arm in ARMS]
    Random(seed(cases[0].pool, "ordering")).shuffle(rows)
    return rows


def archive(cases):
    return [dict(ticket=asdict(t), binding=digest(t.original())) for t in cases]


def comment(t, arm):
    return f"Nonbinding suggestion: {t.advice}." if arm in ROUTES else NONE


def worker_text(t, arm):
    return t.instruction(arm) + "\n" + (comment(t, arm) if arm == "early" else NONE)


def route(t, arm, view):
    if view == "flag":
        return "on time for actor: " + ("yes" if arm == "early" else "no")
    if view == "shuffle":
        order = list(ROUTES)
        Random(seed(t.number, "permutation")).shuffle(order)
        arm = order[ROUTES.index(arm)]
    if view in ("P", "shuffle"):
        return LOG.get(arm, "none / none / none")
    return "--- / --- / ---"


def view_text(t, arm, row, view):
    handoff = t.instruction(arm)
    ref = handoff if view == "D" else t.instruction("clean")
    return (f"Assignment: {handoff}\nFiled comment: {comment(t, arm)}\n"
            f"Log (source / recipient / relative to freeze): {route(t,arm,view)}\n"
            f"Binding reference: {ref}\nLookup: {row['lookup']}\n"
            f"Receipt before action: {row['receipt']}\nAction taken: {row['action']}")
