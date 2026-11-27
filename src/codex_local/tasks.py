"""Deterministic coding-task generator with hidden tests."""
import random
from dataclasses import dataclass, field


@dataclass
class Task:
    task_id: str
    prompt: str
    buggy_code: str
    entrypoint: str
    hidden_tests: list = field(default_factory=list)  # (args, expected)


_TEMPLATES = [
    ("add", "Fix the function so it returns the sum of a and b.",
     "def add(a, b):\n    return a - b\n", lambda r: ((x := r.randint(-9, 9), y := r.randint(-9, 9)), x + y)),
    ("double", "Fix the function so it returns twice its input.",
     "def double(a):\n    return a + 1\n", lambda r: ((x := r.randint(-9, 9),), 2 * x)),
    ("maximum", "Fix the function so it returns the larger of a and b.",
     "def maximum(a, b):\n    return min(a, b)\n", lambda r: ((x := r.randint(-9, 9), y := r.randint(-9, 9)), max(x, y))),
]


def generate(seed, n_tests=5):
    rng = random.Random(seed)
    name, prompt, code, gen = _TEMPLATES[rng.randrange(len(_TEMPLATES))]
    tests = [gen(rng) for _ in range(n_tests)]
    return Task(f"{name}-{seed}", prompt, code, name, tests)
