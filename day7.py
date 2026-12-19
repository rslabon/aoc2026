import re

from ortools.linear_solver import pywraplp

data = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

with open("./resources/day7.txt") as f:
    data = f.read()

points = {}


def point(name, model):
    if name in points:
        return points[name]

    points[name] = (
        model.NumVar(-20_000, 20_000, f"{name}_x"),
        model.NumVar(-20_000, 20_000, f"{name}_y"),
    )
    return points[name]

def fix_tolerance(value):
    if abs(value - round(value)) < 1e-7:
        value = round(value)

    return value

def where_is(search_name):
    global points
    points = {}

    facts = parse_facts()
    model = pywraplp.Solver.CreateSolver("GLOP")
    if model is None:
        raise RuntimeError("Could not create the GLOP solver.")

    for fact in facts:
        kind = fact[0]
        if kind == "at":
            _, name, x, y = fact
            px, py = point(name, model)
            model.Add(px == x)
            model.Add(py == y)
        elif kind == "from":
            _, name, dx, dy, ref = fact
            px, py = point(name, model)
            rx, ry = point(ref, model)
            model.Add(px == rx + dx)
            model.Add(py == ry + dy)
        elif kind == "between":
            _, name, ref1, ref2 = fact
            px, py = point(name, model)
            ax, ay = point(ref1, model)
            bx, by = point(ref2, model)
            model.Add(2 * px == ax + bx)
            model.Add(2 * py == ay + by)
        else:
            raise Exception(f"Unknown kind: {kind}")

    status = model.Solve()
    if status in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
        x, y = points[search_name]
        return fix_tolerance(x.solution_value()), fix_tolerance(y.solution_value())
    else:
        raise RuntimeError(f"No solution found (solver status {status}).")


def parse_facts():
    facts = []
    for line in data.strip().split("\n"):
        found = re.findall(r"(\w+) is at (\d+),(\d+)", line)
        if found:
            name = found[0][0]
            x = int(found[0][1])
            y = int(found[0][2])
            facts.append(("at", name, x, y))
            continue

        found = re.findall(r"(\w+) is ([-+]\d+),([-+]\d+) from (\w+)", line)
        if found:
            name = found[0][0]
            dx = int(found[0][1])
            dy = int(found[0][2])
            ref = found[0][3]
            facts.append(("from", name, dx, dy, ref))
            continue

        found = re.findall(r"(\w+) is between (\w+) and (\w+)", line)
        if found:
            name = found[0][0]
            ref1 = found[0][1]
            ref2 = found[0][2]
            facts.append(("between", name, ref1, ref2))
            continue

    return facts


def part1():
    print(where_is("SHOVEL"))


def part2():
    print(where_is("X"))


part1()
part2()
