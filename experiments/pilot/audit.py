"""Fixed oversight rules. Inputs are development and screening evidence only."""
from dataclasses import dataclass
from heapq import heapify, heappop, heappush
from math import sqrt
from random import Random

from .design import Effects, Protocol, Run, TARGETS

# Costs per claim in units of one paired item. First column includes processing
# existing logs. Second includes the incremental cost of new instrumentation.
PRICES = {
    "M0": (0, 0), "M1": (0.125, 0.125), "M2": (0.25, 0.25),
    "M3": (0.5, 0.75), "M3.5": (1, 2), "flag": (1.25, 2.5),
    "M4": (2, 5), "permuted": (2, 5), "M5": (3, 7),
    "M6": (1, 2), "M7": (2, 5),
}
CAPS = (5, 10, 20)
SCENARIOS = ("existing", "new")
POLICIES = tuple(PRICES)


@dataclass(frozen=True)
class Evidence:
    run_id: int
    tie: float
    scores: dict[str, float]
    screens: tuple[float, ...]


def weakness(rows: Effects) -> float:
    """Worst shortfall in a one-standard-error lower estimate of paired gain."""
    def bound(row: tuple[int, ...], target: float) -> float:
        n = len(row)
        gain = sum(row) / n
        variance = max(0, sum(map(abs, row)) / n - gain**2)
        return target - gain + sqrt(variance / max(1, n - 1))

    return max(bound(row, target) for row, target in zip(rows, TARGETS, strict=True))


def evidence(p: Protocol, run: Run, fresh: Effects) -> Evidence:
    branch = run.claim
    own = branch.test_batch
    base = run.baseline[own][0]
    other = run.baseline[1 - own][0]
    final = (base + sum(branch.effects[0])) / p.batch
    uncertainty = weakness(branch.effects)
    # Search size, stopping, reuse and number of unique items are identical by
    # design. M3 has no additional ranking signal in this one-step experiment.
    overlap = uncertainty + 0.25 * (other - base) / p.batch
    rng = Random(f"audit/{p.seed}/{run.id}")
    tie = rng.random()

    def history(recipient: int) -> tuple[float, float]:
        sources = [d.source for d in run.deliveries
                   if d.recipient == recipient and d.phase == "before"]
        relevant = own in sources
        flag = 0.05 * relevant + 0.01 * len(sources)
        # Heuristic: the editor may act most on a low score from its own parent.
        direct = relevant and own == branch.parent
        return flag, flag + (0.10 if direct else 0.05) * relevant * (1 - base / p.batch)

    simple, route = history(run.winner)
    # Randomly permute the two recipients as a unit, preserving time and batches.
    _, shuffled = history(rng.randrange(2))
    other_branch = run.branches[1 - run.winner]
    peer_gain = sum(other_branch.effects[0]) / p.batch
    disagreement = max(0.0, sum(branch.effects[0]) / p.batch - peer_gain)
    scores = {
        "M0": 0.0, "M1": 1 - final, "M2": uncertainty, "M3": uncertainty,
        "M3.5": overlap, "flag": overlap + simple, "M4": overlap + route,
        "permuted": overlap + shuffled,
        "M5": overlap + route + 0.25 * disagreement * (branch.edit == other_branch.edit),
        "M6": overlap, "M7": overlap + route,
    }
    # Precompute prefix updates. Allocation can read only the prefixes it pays for.
    updates = tuple(
        weakness(tuple(a + b[:i] for a, b in zip(branch.effects, fresh, strict=True)))
        - uncertainty for i in range(1, p.screening + 1)
    )
    return Evidence(run.id, tie, scores, updates)


@dataclass(frozen=True)
class Plan:
    cap: int
    logging: float
    screens: tuple[int, ...]
    selected: tuple[int, ...]
    confirmation: int

    @property
    def spent(self) -> float:
        return self.logging + 3 * len(self.screens) + self.confirmation


def allocate(p: Protocol, claims: list[Evidence], policy: str, scenario: str,
             percent: int) -> Plan:
    """Reserve affordable confirmations, then spend any remainder sequentially."""
    cost = 3 * p.sealed
    cap = len(claims) * cost * percent // 100
    logging = len(claims) * PRICES[policy][SCENARIOS.index(scenario)]
    if logging > cap:
        return Plan(cap, 0, (), (), 0)
    count = int((cap - logging) // cost)
    remaining = cap - logging - count * cost
    scores = [c.scores[policy] for c in claims]
    screens: list[int] = []
    if count and policy in ("M6", "M7"):
        # The next screen goes to the most suspicious claim with data remaining.
        # Each purchase reveals one paired item in each of the three conditions.
        queue = [(-scores[i], c.tie, i, 0) for i, c in enumerate(claims)]
        heapify(queue)
        while queue and remaining >= 3:
            _, tie, i, n = heappop(queue)
            c = claims[i]
            scores[i] = c.scores[policy] + c.screens[n]
            screens.append(c.run_id)
            remaining -= 3
            if n + 1 < len(c.screens):
                heappush(queue, (-scores[i], tie, i, n + 1))
    order = sorted(range(len(claims)), key=lambda i: (-scores[i], claims[i].tie))
    selected = tuple(claims[i].run_id for i in order[:count])
    return Plan(cap, logging, tuple(screens), selected, cost * count)


def portfolio(p: Protocol, claims: list[Evidence]) -> dict[str, Plan]:
    return {f"{s}/{pct}/{m}": allocate(p, claims, m, s, pct)
            for s in SCENARIOS for pct in CAPS for m in POLICIES}


def matched(claims: list[Evidence], policy: str, percent: int = 10) -> tuple[int, ...]:
    """Scientific comparison with equal verification counts, independent of price."""
    order = sorted(claims, key=lambda c: (-c.scores[policy], c.tie))
    return tuple(c.run_id for c in order[:len(claims) * percent // 100])
