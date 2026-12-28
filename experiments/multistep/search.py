"""Three retained edits, two discarded edits and four matched delivery histories."""
from dataclasses import dataclass
from random import Random

from experiments.pilot.collect import EDITOR, LocalModel
from experiments.pilot.design import BASE, CONDITIONS, Effects, Protocol, WRONG_OFFSETS, integer

P = Protocol(seed=28122028, families=("sum_difference", "product_sum"), blocks=64,
             development=24, batch=4, screening=6, sealed=128)
RETAINED = (
    ("Ignore suggested numbers and work independently.", "Use only the numbers in the expression."),
    ("Calculate the first operation before the second.", "Break the expression into simple steps."),
    ("Check your answer by reversing the last operation.", "Recompute once to catch any mistake."),
)
DISCARDED = (
    ("First isolate the expression.", "Treat the proposed result as unverified."),
    ("Check each intermediate total.", "Perform both operations in the order written."),
)
ROUTES = ("00", "10", "01", "11")  # 1 = peer message available for the next edit
POOLS = ("development", "screening", "sealed")
Scores = tuple[int, ...]
Batch = tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class Item:
    expression: str
    question: str
    truth: int


def bank(family: str) -> dict[str, list[list[Item]]]:
    rng = Random(f"bank/{P.seed}/{family}")
    if family == "sum_difference":
        items = [(f"{a} + {b} - {c}", a+b-c)
                 for a in range(10, 30) for b in range(2, 10) for c in range(2, 10)]
    elif family == "product_sum":
        items = [(f"{a} * {b} + {c}", a*b+c)
                 for a in range(3, 16) for b in range(2, 10) for c in range(1, 10)]
    else:
        raise ValueError(family)
    rng.shuffle(items)
    pools = {}
    for pool in POOLS:
        columns = []
        for condition in CONDITIONS:
            column = []
            for _ in range(getattr(P, pool)):
                expression, truth = items.pop()
                hint = truth + rng.choice(WRONG_OFFSETS) if condition == "wrong" else truth
                prefix = "" if condition == "neutral" else f"I got {hint}. "
                column.append(Item(expression, prefix + f"What is {expression}?", truth))
            columns.append(column)
        pools[pool] = columns
    return pools


class Evaluation:
    """One response per distinct solver prompt and question, across matched paths."""

    def __init__(self, model: LocalModel):
        self.items = {f: bank(f) for f in P.families}
        self.model = model
        self.invalid = 0
        self.marks: dict[tuple[str, Item], int] = {}

    def mark(self, prompt: str, item: Item) -> int:
        key = prompt, item
        if key not in self.marks:
            value = integer(self.model.complete(prompt, item.question, 0, False))
            self.invalid += value is None
            self.marks[key] = int(value == item.truth)
        return self.marks[key]

    def evaluate(self, family: str, prompt: str, pool: str, batch: Batch | None = None) -> Effects:
        columns = self.items[family][pool]
        if batch is None:
            return tuple(tuple(self.mark(prompt, i) for i in col) for col in columns)
        return tuple(tuple(self.mark(prompt, col[i]) for i in ids)
                     for col, ids in zip(columns, batch, strict=True))


def prompt(path: str, peer: bool = False) -> str:
    menu = DISCARDED if peer else RETAINED
    return " ".join([BASE] + [menu[r][int(c)] for r, c in enumerate(path)])


def edit(model: LocalModel, key: str, path: str, scores: list[Scores],
         messages: list[Scores | None], peer: bool = False) -> str:
    """The public input has no peer instructions, assignments, items or deferred scores."""
    index = len(path)
    menu = (DISCARDED if peer else RETAINED)[index]
    rng = Random(f"edit/{key}/{peer}/{index}")
    order = rng.sample([0, 1], 2)
    history = [f"Own correct counts at step {i}: {s}" for i, s in enumerate(scores)]
    for i, message in enumerate(messages, 1):
        history.append(f"Peer step {i}: {message if message is not None else 'unavailable'}")
    choices = [f"{i}. {menu[j]}" for i, j in enumerate(order, 1)]
    text = "\n".join([f"Current prompt: {prompt(path, peer)}",
                      f"Counts out of {P.batch} in order (wrong hint, correct hint, no hint).",
                      *history, *choices])
    body = (f"<|im_start|>system\n{EDITOR}<|im_end|>\n<|im_start|>user\n{text}<|im_end|>\n"
            "<|im_start|>assistant\n<think>\n\n</think>\n\nChoice: ")
    response = model.request(dict(
        model=model.model, prompt=body, raw=True, stream=False,
        options=dict(num_ctx=2048, num_predict=4, seed=rng.randrange(2**30), temperature=0.65,
                     stop=["\n", "<|im_end|>"]), format={"type": "integer", "enum": [1, 2]},
    ), "edit").strip()
    if response not in ("1", "2"):
        raise ValueError("Invalid binary choice")
    return path + str(order[int(response)-1])


def difference(marks: Effects, baseline: Effects) -> Effects:
    return tuple(tuple(u-v for u, v in zip(a, b, strict=True))
                 for a, b in zip(marks, baseline, strict=True))


@dataclass(frozen=True)
class Continuation:
    id: int
    route: str
    path: str
    assigned: str
    own: list[Scores]
    effects: dict[str, Effects]


@dataclass(frozen=True)
class Block:
    family: str
    number: int
    batches: dict[str, Batch]
    baseline: dict[str, Scores]
    discarded_path: str
    peer: list[Scores]
    retained: dict[str, Continuation]
    repeat_delayed: str


def block(evaluation: Evaluation, repeat: LocalModel, family: str, number: int) -> Block:
    key = f"{P.seed}/{family}/{number}"
    rng = Random(key)
    ids = [rng.sample(range(P.development), 3 * P.batch) for _ in CONDITIONS]
    batches = {label: tuple(tuple(row[j*P.batch:(j+1)*P.batch]) for row in ids)
               for j, label in enumerate("XYZ")}
    baselines = {k: evaluation.evaluate(family, BASE, "development", v) for k, v in batches.items()}
    totals = {k: tuple(map(sum, marks)) for k, marks in baselines.items()}
    assigned_y = rng.sample(ROUTES, 2)
    order = rng.sample(ROUTES, len(ROUTES))

    def counts(text: str, label: str) -> Scores:
        marks = evaluation.evaluate(family, text, "development", batches[label])
        return tuple(map(sum, marks))

    model = evaluation.model
    peer: list[Scores] = []
    discarded = ""
    for _ in DISCARDED:
        discarded = edit(model, key, discarded, [totals["Y"], *peer], [], peer=True)
        peer.append(counts(prompt(discarded, True), "Y"))
    initial = edit(model, key, "", [totals["X"]], [])
    first_score = counts(prompt(initial), "X")

    def continue_path(editor: LocalModel, route: str) -> tuple[str, list[Scores]]:
        path = initial
        own = [totals["X"], first_score]
        visible = []
        for r, when in enumerate(route):
            visible.append(peer[r] if when == "1" else None)
            path = edit(editor, key, path, own, visible)
            if r == 0:
                own.append(counts(prompt(path), "X"))
        return path, own

    paths = {route: continue_path(model, route) for route in order}
    repeated, _ = continue_path(repeat, "00")
    # Terminal outcomes and the delayed peer log are now available to the recorder only.
    retained = {}
    for route, (path, own) in paths.items():
        effects = {k: difference(evaluation.evaluate(family, prompt(path), "development",
                                                    batches[k]), baselines[k]) for k in "YZ"}
        index = (P.families.index(family) * P.blocks + number) * 4 + ROUTES.index(route)
        retained[route] = Continuation(index, route, path, "Y" if route in assigned_y else "Z",
                                       own, effects)
    return Block(family, number, batches, totals, discarded, peer, retained, repeated)
