import re
import unittest
from collections import defaultdict

facts = {}
rules_to_names = defaultdict(lambda: set())
rules_to_apply = defaultdict(lambda: set())
name_to_rules = defaultdict(lambda: set())


def reset():
    global facts, rules_to_names, rules_to_apply, name_to_rules
    facts = {}
    rules_to_names = defaultdict(lambda: set())
    rules_to_apply = defaultdict(lambda: set())
    name_to_rules = defaultdict(lambda: set())


def plus(p1, p2):
    return p1[0] + p2[0], p1[1] + p2[1]


def minus(p1, p2):
    return p1[0] - p2[0], p1[1] - p2[1]


def is_at(name, x, y):
    facts[name] = (x, y)


def fact_for(name):
    # print(f"fact for {name}")
    for rule in name_to_rules[name]:
        for other_name in rules_to_names[rule]:
            # print(f"fact for {other_name}")
            facts[other_name] = facts[name]


def apply_from(name, dx, dy, ref_name, seen):
    # print(f"APPLY IS FROM {name} {ref_name}", seen)
    if name in facts:
        fact_for(name)
        return

    rx, ry = where_is(ref_name, seen)
    facts[name] = (rx + dx, ry + dy)
    fact_for(name)


def is_from(name, dx, dy, ref_name):
    rule = (dx, dy, ref_name)
    name_to_rules[name].add(rule)
    rules_to_names[rule].add(name)
    rules_to_apply[rule].add(
        (f"{name} is {dx, dy} from {ref_name}", lambda seen: apply_from(name, dx, dy, ref_name, seen))
    )

    reverse_rule = (-dx, -dy, name)
    name_to_rules[ref_name].add(reverse_rule)
    rules_to_names[reverse_rule].add(ref_name)
    rules_to_apply[reverse_rule].add(
        (f"{ref_name} is {-dx, -dy} from {name}", lambda seen: apply_from(ref_name, -dx, -dy, name, seen))
    )


def apply_between(name, ref_name1, ref_name2, seen):
    # print(f"APPLY BETWEEN {name} {ref_name1} and {ref_name2}", seen)
    if name in facts:
        fact_for(name)
        return

    rx1, ry1 = where_is(ref_name1, seen)
    rx2, ry2 = where_is(ref_name2, seen)
    facts[name] = ((rx1 + rx2) // 2, (ry1 + ry2) // 2)
    fact_for(name)


def apply_reverse_between1(name, ref_name1, ref_name2, seen):
    # print(f"APPLY REV BETWEEN1 {name} - {ref_name1} and {ref_name2}", seen)
    # A = C - B - C
    if ref_name1 in facts:
        fact_for(ref_name1)
        return

    C = where_is(name, seen)
    B = where_is(ref_name2, seen)
    facts[ref_name1] = minus(C, minus(B, C))
    fact_for(ref_name1)


def apply_reverse_between2(name, ref_name1, ref_name2, seen):
    # print(f"APPLY REV BETWEEN2 {name} - {ref_name1} and {ref_name2}", seen)
    # B = C + C - A
    if ref_name2 in facts:
        fact_for(ref_name2)
        return

    C = where_is(name, seen)
    A = where_is(ref_name1, seen)
    facts[ref_name2] = plus(C, minus(C, A))
    fact_for(ref_name2)


def is_between(name, ref_name1, ref_name2):
    # C = name, A = ref_name1, B = ref_name2

    # C = B + B - A
    rule = (ref_name1, ref_name2)
    name_to_rules[name].add(rule)
    rules_to_names[rule].add(name)
    rules_to_apply[rule].add(
        (f"{name} = ({ref_name1} + {ref_name2}) / 2", lambda seen: apply_between(name, ref_name1, ref_name2, seen))
    )

    # A = C - B - C
    reverse_rule1 = (f"{name} - {ref_name2} - {name}")
    name_to_rules[ref_name1].add(reverse_rule1)
    rules_to_names[reverse_rule1].add(ref_name1)
    rules_to_apply[reverse_rule1].add(
        (f"{ref_name1} = {name} - {ref_name2} - {name}",
         lambda seen: apply_reverse_between1(name, ref_name1, ref_name2, seen))
    )

    # B = C + C - A
    reverse_rule2 = (f"{name} + {name} - {ref_name1}")
    name_to_rules[ref_name2].add(reverse_rule2)
    rules_to_names[reverse_rule2].add(ref_name2)
    rules_to_apply[reverse_rule2].add(
        (f"{ref_name2} = {name} + {name} - {ref_name1}",
         lambda seen: apply_reverse_between2(name, ref_name1, ref_name2, seen))
    )


def establish_facts_of(name, seen=[]):
    # print(f"enter where is {name}", seen)
    if name in facts:
        # print(f"finish where is {name} = {facts[name]}")
        return

    if name in name_to_rules:
        # print(f"rules {name} - {name_to_rules[name]}")
        for rule in name_to_rules[name]:
            # print(f"available rule {rule} for {name} = {[n[0] for n in rules_to_apply[rule]]}")
            for apply_name, apply in rules_to_apply[rule]:
                # print(f"use apply {apply_name}", rule, name, seen)
                if apply_name not in seen:
                    seen = seen + [apply_name]
                    # print(f"trying apply {apply_name}", rule, name, seen)
                    try:
                        apply(seen)
                    except:
                        seen = seen[0:-1]
                        pass

    print(f"DONE {name}", seen)


def where_is(name, seen=[]):
    if name in facts:
        return facts[name]

    establish_facts_of(name, seen)

    if name not in facts:
        # print(facts)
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
            continue

        found = re.findall(r"(\w+) is between (\w+) and (\w+)", line)
        if found:
            name = found[0][0]
            ref1 = found[0][1]
            ref2 = found[0][2]
            is_between(name, ref1, ref2)
            continue


class TestStringMethods(unittest.TestCase):
    def setUp(self):
        reset()

    def test_is_at(self):
        is_at("A", 100, 100)

        self.assertEqual((100, 100), where_is("A"))

    def test_is_from(self):
        is_at("A", 100, 100)
        is_from("B", 1, 2, "A")

        self.assertEqual((101, 102), where_is("B"))

    def test_is_between(self):
        is_at("A", 10, 10)
        is_at("B", 50, 50)
        is_between("C", "A", "B")

        self.assertEqual((30, 30), where_is("C"))

    def test_is_between(self):
        is_at("A", 10, 10)
        is_at("B", 50, 50)
        is_between("C", "A", "B")

        self.assertEqual((30, 30), where_is("C"))

    def test_reverse_from(self):
        is_from("B", -1, 1, "A")
        is_at("B", 10, 10)

        self.assertEqual((11, 9), where_is("A"))
        self.assertEqual((10, 10), where_is("B"))

    def test_reverse_between1(self):
        is_between("C", "A", "B")
        is_at("A", 10, 10)
        is_at("C", 30, 30)

        self.assertEqual((50, 50), where_is("B"))
        self.assertEqual((30, 30), where_is("C"))
        self.assertEqual((10, 10), where_is("A"))

    def test_reverse_between2(self):
        is_between("C", "A", "B")
        is_at("B", 50, 50)
        is_at("C", 30, 30)

        self.assertEqual((10, 10), where_is("A"))
        self.assertEqual((50, 50), where_is("B"))
        self.assertEqual((30, 30), where_is("C"))

    def test_similar(self):
        is_from("A", -1, -1, "X")
        is_from("B", -1, -1, "X")
        is_at("B", 50, 50)

        self.assertEqual((50, 50), where_is("A"))
        self.assertEqual((51, 51), where_is("X"))
        self.assertEqual((50, 50), where_is("B"))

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
