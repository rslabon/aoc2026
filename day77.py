import re
import unittest
from collections import defaultdict

facts = {}
rfacts = defaultdict(lambda: set())
rules_to_names = defaultdict(lambda: set())
rules_to_apply = defaultdict(lambda: set())
name_to_rules = defaultdict(lambda: set())
rules = set()
apply_rules = set()
missing = set()


def reset():
    global facts, rules_to_names, rules_to_apply, name_to_rules, apply_rules, rules, rfacts
    facts = {}
    rfacts = defaultdict(lambda: set())
    rules_to_names = defaultdict(lambda: set())
    rules_to_apply = defaultdict(lambda: set())
    name_to_rules = defaultdict(lambda: set())
    apply_rules = set()
    rules = set()


def plus(p1, p2):
    return p1[0] + p2[0], p1[1] + p2[1]


def minus(p1, p2):
    return p1[0] - p2[0], p1[1] - p2[1]


def is_at(name, x, y):
    facts[name] = (x, y)
    rfacts[(x, y)].add(name)
    for other_name in alternative_names(name):
        rfacts[(x, y)].add(other_name)

    fact_for(name)


def fact_for(name):
    for other_name in alternative_names(name):
        facts[other_name] = facts[name]


def apply_from(name, dx, dy, ref_name):
    if name in facts:
        fact_for(name)
        return False

    if ref_name not in facts:
        missing.add(f"{name} [X {name in facts}] is from {ref_name} MISSING")
        # alternative_name = alternative_facts(ref_name)
        # if alternative_name:
        #     is_from(name, dx, dy, alternative_name)

        return False

    rx, ry = where_is(ref_name)
    x, y = (rx + dx, ry + dy)
    is_at(name, x, y)

    # xxx = (x + dx, y + dy)
    # for n in rfacts[xxx]:
    #     is_between(name, ref_name, n)
    #     is_between(name, n, ref_name)

    return True


def is_from(name, dx, dy, ref_name):
    if (name, dx, dy, ref_name) in rules:
        return

    rules.add((name, dx, dy, ref_name))

    rule = (dx, dy, ref_name)
    name_to_rules[name].add(rule)
    rules_to_names[rule].add(name)
    apply_rule = (name, lambda: apply_from(name, dx, dy, ref_name))
    apply_rules.add(apply_rule)
    rules_to_apply[rule].add(apply_rule)


def alternative_names(name, names=None):
    if names is None:
        names = set()

    for rule in name_to_rules[name]:
        for other_name in rules_to_names[rule]:
            if other_name != name and other_name not in names:
                names.add(other_name)

    return names - {name}


def alternative_facts(name):
    for other_name in alternative_names(name):
        if other_name in facts:
            return other_name

    return None


def apply_betweenC(C, A, B):
    if C in facts:
        fact_for(C)
        return False

    if A not in facts or not B in facts:
        missing.add(
            f"{C} [X {C in facts}] is between {A} - {B} {A in facts} {B in facts}")
        return False

    rx1, ry1 = where_is(A)
    rx2, ry2 = where_is(B)
    x, y = ((rx1 + rx2) // 2, (ry1 + ry2) // 2)
    is_at(C, x, y)

    # dx, dy = minus(facts[B], facts[C])
    # is_from(A, -dx, -dy, C)
    #
    # dx, dy = minus(facts[C], facts[A])
    # is_from(B, dx, dy, C)
    #
    # dx, dy = minus(facts[C], facts[A])
    # is_from(C, dx, dy, A)
    #
    # dx, dy = minus(facts[B], facts[C])
    # is_from(C, -dx, -dy, B)

    fact_for(C)
    return True


def apply_reverse_betweenA(C, A, B):
    # A = 2 * C - B
    if A in facts:
        fact_for(A)
        return False

    if C not in facts or B not in facts:
        missing.add(
            f"{A} [X {A in facts}] is reverse between1 {C} - {B} {C in facts} {B in facts}")

        # alternative_name = alternative_facts(C)
        # alternative_name2 = alternative_facts(B)
        # if alternative_name and alternative_name2:
        #     is_betweenA(alternative_name, A, alternative_name2)
        # elif alternative_name:
        #     is_betweenA(alternative_name, A, B)
        # elif alternative_name2:
        #     is_betweenA(C, A, alternative_name2)

        return False

    C = where_is(C)
    B = where_is(B)
    x, y = minus(plus(C, C), B)
    is_at(A, x, y)
    return True


def apply_reverse_betweenB(C, A, B):
    # B = 2 * C - A
    if B in facts:
        fact_for(B)
        return False

    if C not in facts or A not in facts:
        missing.add(
            f"{B} [X {B in facts}] is reverse between2 {C} - {A} {C in facts} {A in facts}")
        return False

    C = where_is(C)
    A = where_is(A)
    x, y = minus(plus(C, C), A)
    is_at(B, x, y)
    return True


def is_between(C, A, B):
    # [A]<--->[C]<--->[B]

    # C = (A + B) / 2
    is_betweenC(C, A, B)

    # A = 2 * C - B
    is_betweenA(C, A, B)

    # B = 2 * C - A
    is_betweenB(C, A, B)


def is_betweenC(C, A, B):
    rule = (A, B)
    if (C, A, B) in rules:
        return

    rules.add((C, A, B))

    name_to_rules[C].add(rule)
    rules_to_names[rule].add(C)
    apply_rule = (C, lambda: apply_betweenC(C, A, B))
    apply_rules.add(apply_rule)
    rules_to_apply[rule].add(apply_rule)


def is_betweenA(C, A, B):
    reverse_rule = (f"2 * {C} - {B}")
    if (A, reverse_rule) in rules:
        return

    rules.add((A, reverse_rule))

    name_to_rules[A].add(reverse_rule)
    rules_to_names[reverse_rule].add(A)
    apply_reverse_rule = (A, lambda: apply_reverse_betweenA(C, A, B))
    apply_rules.add(apply_reverse_rule)
    rules_to_apply[reverse_rule].add(apply_reverse_rule)


def is_betweenB(C, A, B):
    reverse_rule = (f"2 * {C} - {A}")
    if (B, reverse_rule) in rules:
        return

    rules.add((B, reverse_rule))

    name_to_rules[B].add(reverse_rule)
    rules_to_names[reverse_rule].add(B)
    apply_reverse_rule = (B, lambda: apply_reverse_betweenB(C, A, B))
    apply_rules.add(apply_reverse_rule)
    rules_to_apply[reverse_rule].add(apply_reverse_rule)


def establish_facts():
    global apply_rules, missing
    tmp = set(apply_rules)
    while tmp:
        missing = set()
        print("=" * 50)
        applied = set()
        for name, apply in tmp:
            if apply():
                applied.add((name, apply))

        new_apply_rules = apply_rules - tmp
        tmp = tmp - applied | new_apply_rules
        apply_rules = set(tmp)

        print("NEW", len(new_apply_rules))
        print("APPLIED", len(applied))
        print("FACTS", len(facts.keys()))

        if not applied:
            for m in sorted(missing):
                print(m)
            # for m in sorted([f"{r} {r[0] in facts}" for r in rules]):
            #     print(m)
            return


def where_is(name):
    if name in facts:
        return facts[name]

    establish_facts()

    if name not in facts:
        # print(facts)
        # print("*" * 50)
        # print(apply_rules)
        raise Exception("not in facts!")

    return facts[name]


def load(data):
    reset()

    for line in data.strip().split("\n"):
        found = re.findall(r"(\w+) is at (\d+),(\d+)", line)
        if found:
            name = found[0][0]
            x = int(found[0][1])
            y = int(found[0][2])
            is_at(name, x, y)
            continue

        found = re.findall(r"(\w+) is ([-+]\d+),([-+]\d+) from (\w+)", line)
        if found:
            name = found[0][0]
            dx = int(found[0][1])
            dy = int(found[0][2])
            ref = found[0][3]
            is_from(name, dx, dy, ref)
            is_from(ref, -dx, -dy, name)
            for n in alternative_names(name):
                is_from(n, dx, dy, ref)
            for n in alternative_names(ref):
                is_from(name, dx, dy, n)
            continue

        found = re.findall(r"(\w+) is between (\w+) and (\w+)", line)
        if found:
            name = found[0][0]
            ref1 = found[0][1]
            ref2 = found[0][2]
            is_between(name, ref1, ref2)
            for n in alternative_names(name):
                is_between(n, ref1, ref2)
            for n in alternative_names(ref1):
                is_between(name, n, ref2)
            for n in alternative_names(ref2):
                is_between(name, ref1, n)

            is_between(name, ref2, ref1)
            for n in alternative_names(name):
                is_between(n, ref2, ref1)
            for n in alternative_names(ref1):
                is_between(name, ref2, n)
            for n in alternative_names(ref2):
                is_between(name, n, ref1)
            continue

        raise "parse error!"


class TestStringMethods(unittest.TestCase):
    def setUp(self):
        reset()

    def test_is_at(self):
        load("""
        A is at 100,100
        """)

        self.assertEqual((100, 100), where_is("A"))

    def test_is_from(self):
        load("""
        A is at 100,100
        B is +1,+2 from A
        """)

        self.assertEqual((101, 102), where_is("B"))

    def test_is_between(self):
        load("""
        A is at 10,10
        B is at 50,50
        C is between A and B
        """)

        self.assertEqual((30, 30), where_is("C"))

    def test_reverse_from(self):
        load("""
        B is -1,+1 from A
        B is at 10,10
        """)

        self.assertEqual((11, 9), where_is("A"))
        self.assertEqual((10, 10), where_is("B"))

    def test_reverse_between1(self):
        load("""
        C is between A and B
        A is at 10,10
        C is at 30,30
        """)

        self.assertEqual((50, 50), where_is("B"))
        self.assertEqual((30, 30), where_is("C"))
        self.assertEqual((10, 10), where_is("A"))

    def test_reverse_between2(self):
        load("""
        C is between A and B
        B is at 50,50
        C is at 30,30
        """)

        self.assertEqual((10, 10), where_is("A"))
        self.assertEqual((50, 50), where_is("B"))
        self.assertEqual((30, 30), where_is("C"))

    def test_similar(self):
        load("""
        A is -1,-1 from X
        B is -1,-1 from X
        B is at 50,50
        """)

        self.assertEqual((50, 50), where_is("A"))
        self.assertEqual((51, 51), where_is("X"))
        self.assertEqual((50, 50), where_is("B"))

    def test_alternative_names(self):
        load("""
        A is -1,-1 from X
        B is -1,-1 from X
        C is -1,-1 from X
        B is at 50,50
        """)

        self.assertEqual({"B", "C"}, alternative_names("A"))
        self.assertEqual({"A", "B"}, alternative_names("C"))
        self.assertEqual({"A", "C"}, alternative_names("B"))
        self.assertEqual(set(), alternative_names("X"))

        self.assertEqual((50, 50), where_is("A"))
        self.assertEqual((50, 50), where_is("B"))
        self.assertEqual((50, 50), where_is("C"))
        self.assertEqual((51, 51), where_is("X"))

    def test_data(self):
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
        load(data)

        self.assertEqual((10185, 13797), where_is("SHOVEL"))

    def test_part1(self):
        with open("./resources/day7.txt") as f:
            data = f.read()

        load(data)

        self.assertEqual((10044, 11358), where_is("SHOVEL"))

    def test_part2(self):
        with open("./resources/day7.txt") as f:
            data = f.read()

        load(data)

        self.assertEqual((1, 1), where_is("X"))


if __name__ == '__main__':
    unittest.main()
