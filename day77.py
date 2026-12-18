import re
import unittest
from collections import defaultdict

name_to_fact = {}
fact_to_names = defaultdict(lambda: set())
rules_to_names = defaultdict(lambda: set())
rules_to_apply = defaultdict(lambda: set())
name_to_rules = defaultdict(lambda: set())
rules = set()
apply_rules = set()
missing = set()


def reset():
    global name_to_fact, rules_to_names, rules_to_apply, name_to_rules, apply_rules, rules, fact_to_names
    name_to_fact = {}
    fact_to_names = defaultdict(lambda: set())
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
    name_to_fact[name] = (x, y)
    fact_to_names[(x, y)].add(name)
    for other_name in alternative_names(name):
        fact_to_names[(x, y)].add(other_name)

    fact_for(name)


def fact_for(name):
    for other_name in alternative_names(name):
        name_to_fact[other_name] = name_to_fact[name]


def apply_from(name, dx, dy, ref_name):
    if name in name_to_fact:
        fact_for(name)
        return False

    if ref_name not in name_to_fact:
        alternative_name = alternative_name_from_facts(ref_name)
        if alternative_name:
            return apply_from(name, dx, dy, alternative_name)

        missing.add(f"{name} [X {name in name_to_fact}] is {(dx,dy)} from {ref_name} MISSING")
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

    points = [name_to_fact[n] for n in names | {name} if n in name_to_fact]
    for point in points:
        names |= fact_to_names[point]

    return names - {name}


def alternative_name_from_facts(name):
    for other_name in alternative_names(name):
        if other_name in name_to_fact:
            return other_name

    return None


def apply_betweenC(C, A, B):
    # C = (A + B) / 2
    if C in name_to_fact:
        fact_for(C)
        return False

    if A not in name_to_fact or not B in name_to_fact:
        alternative_A = alternative_name_from_facts(A)
        alternative_B = alternative_name_from_facts(B)

        if A not in name_to_fact and alternative_A and B in name_to_fact:
            return apply_reverse_betweenA(C, alternative_A, B)
        elif A in name_to_fact and B not in name_to_fact and alternative_B:
            return apply_reverse_betweenA(C, A, alternative_B)
        elif A not in name_to_fact and alternative_A and B not in name_to_fact and alternative_B:
            return apply_reverse_betweenA(C, alternative_A, alternative_B)

        between_rules = [r for r in name_to_rules[C] if len(r) == 2]
        for r1 in between_rules:
            for r2 in between_rules:
                if r1 == r2:
                    continue
                if r1[0] == r2[0] and r1[1] != r2[1]:
                    if r1[1] not in name_to_fact and r2[1] in name_to_fact:
                        is_at(r1[1], name_to_fact[r2[1]][0], name_to_fact[r2[1]][1])

        missing.add(
            f"{C} [X {C in name_to_fact}] is between {A} - {B} {A in name_to_fact} {B in name_to_fact}")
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
    if A in name_to_fact:
        fact_for(A)
        return False

    if C not in name_to_fact or B not in name_to_fact:
        alternative_C = alternative_name_from_facts(C)
        alternative_B = alternative_name_from_facts(B)

        if C not in name_to_fact and alternative_C and B in name_to_fact:
            return apply_reverse_betweenA(alternative_C, A, B)
        elif C in name_to_fact and B not in name_to_fact and alternative_B:
            return apply_reverse_betweenA(C, A, alternative_B)
        elif C not in name_to_fact and alternative_C and B not in name_to_fact and alternative_B:
            return apply_reverse_betweenA(alternative_C, A, alternative_B)

        missing.add(
            f"{A} [X {A in name_to_fact}] is reverse between1 {C} - {B} {C in name_to_fact} {B in name_to_fact}")
        return False

    C = where_is(C)
    B = where_is(B)
    x, y = minus(plus(C, C), B)
    is_at(A, x, y)
    return True


def apply_reverse_betweenB(C, A, B):
    # B = 2 * C - A
    if B in name_to_fact:
        fact_for(B)
        return False

    if C not in name_to_fact or A not in name_to_fact:
        alternative_C = alternative_name_from_facts(C)
        alternative_A = alternative_name_from_facts(A)

        if C not in name_to_fact and alternative_C and A in name_to_fact:
            return apply_reverse_betweenA(alternative_C, A, B)
        elif C in name_to_fact and A not in name_to_fact and alternative_A:
            return apply_reverse_betweenA(C, alternative_A, B)
        elif C not in name_to_fact and alternative_C and A not in name_to_fact and alternative_A:
            return apply_reverse_betweenA(alternative_C, alternative_A, B)

        missing.add(
            f"{B} [X {B in name_to_fact}] is reverse between2 {C} - {A} {C in name_to_fact} {A in name_to_fact}")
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
    reverse_rule = (f"{A} = 2 * {C} - {B}")
    if (A, reverse_rule) in rules:
        return

    rules.add((A, reverse_rule))

    name_to_rules[A].add(reverse_rule)
    rules_to_names[reverse_rule].add(A)
    apply_reverse_rule = (A, lambda: apply_reverse_betweenA(C, A, B))
    apply_rules.add(apply_reverse_rule)
    rules_to_apply[reverse_rule].add(apply_reverse_rule)


def is_betweenB(C, A, B):
    reverse_rule = (f"{B} = 2 * {C} - {A}")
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
        print("FACTS", len(name_to_fact.keys()))

        if not applied and not new_apply_rules:
            for m in sorted(missing):
                print(m)

            # for m in sorted([f"{r} {r[0] in facts}" for r in rules]):
            #     print(m)
            # print(name_to_fact)
            return


def debug():
    from_rules = [rule for rule in rules if len(rule) == 4]
    from_rules = [rule for rule in from_rules if rule[0] not in name_to_fact]
    # print(from_rules)

    between_rules = [rule for rule in rules if len(rule) == 3]
    between_rules = [rule for rule in between_rules if rule[0] not in name_to_fact]
    # print(between_rules)


def where_is(name):
    if name in name_to_fact:
        return name_to_fact[name]

    establish_facts()

    if name not in name_to_fact:
        print(name_to_fact)
        # print("*" * 50)
        # print(apply_rules)
        # debug()
        raise Exception("not in facts!")

    return name_to_fact[name]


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
        D is at 99,99
        E is at 99,99
        MCB is -10,-123 from DDSB
        MCB is -10,-123 from QBR
        VVWWS is between CC and QK
        VVWWS is between KJPGR and QK
        VVWWS is between QK and WQ
        """)

        self.assertEqual({"B", "C"}, alternative_names("A"))
        self.assertEqual({"A", "B"}, alternative_names("C"))
        self.assertEqual({"A", "C"}, alternative_names("B"))
        self.assertEqual(set(), alternative_names("X"))
        self.assertEqual({"E"}, alternative_names("D"))
        self.assertEqual({"D"}, alternative_names("E"))
        self.assertEqual({"DDSB"}, alternative_names("QBR"))
        self.assertEqual({"KJPGR"}, alternative_names("QK"))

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

    def test_between_the_same(self):
        data = """
        BDB is between PBQ and WHHKSS
        BDB is between QJPCB and PBQ
        WHHKSS is at 100,100
        """
        load(data)

        self.assertEqual((100, 100), where_is("QJPCB"))

    def test_between_the_same2(self):
        data = """
        VVWWS [X False] is between CC - QK True False
        VVWWS [X False] is between KJPGR - QK True False
        VVWWS [X False] is between QK - WQ False True
        """
        load(data)

        self.assertEqual((100, 100), where_is("QJPCB"))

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
