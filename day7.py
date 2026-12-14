import re
from collections import defaultdict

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

data = """
X is -117,+134 from PSV
KNHJVG is -117,+134 from PSV
DV is -297,-110 from KNHJVG
CGSJ is +18,+363 from DV
CGSJ is at 9960,13817
"""

data = """
C is between A and B
B is at 100,100
C is at 75,75
"""

with open("./resources/day7.txt") as f:
    data = f.read()


def resolve(location, ref_name):
    x, y = None, None
    if ref_name in locations:
        for quantum_location in locations[ref_name]:
            try:
                x, y = quantum_location.resolve()
            except:
                continue
    else:
        for quantum_location in thesame_locations[location]:
            if quantum_location != location:
                try:
                    x, y = quantum_location.resolve()
                except:
                    continue

    if x is None or y is None:
        raise "cannot resolve!!!"

    return x, y


class Location:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y

    def is_resolved(self):
        return True

    def is_same_as(self, location):
        return False

    def propagate(self):
        pass

    def resolve(self):
        if self.name in locations:
            for l in locations[self.name]:
                l.x = self.x
                l.y = self.y
                l.propagate()

        return self.x, self.y

    def __repr__(self) -> str:
        return f"{self.name} {self.x},{self.y}"


class RefLocation:
    def __init__(self, name, dx, dy, ref_name):
        self.name = name
        self.dx = dx
        self.dy = dy
        self.ref_name = ref_name
        self.x = None
        self.y = None

    def is_resolved(self):
        return self.x is not None and self.y is not None

    def is_same_as(self, location):
        if isinstance(location, RefLocation):
            return self.dx == location.dx and self.dy == location.dy and self.ref_name == location.ref_name

        return False

    def reverse_engineer_value(self):
        for l in locations[self.ref_name]:
            if l.is_resolved():
                continue

            l.x = self.x - self.dx
            l.y = self.x - self.dy
            l.propagate()

        if not locations[self.ref_name]:
            l = Location(self.ref_name, self.x - self.dx, self.x - self.dy)
            locations[self.ref_name].append(l)

    def propagate(self):
        self.reverse_engineer_value()

        if self.name in locations:
            for l in locations[self.name]:
                if l.is_resolved():
                    continue

                l.x = self.x
                l.y = self.y
                l.propagate()

        for l in thesame_locations[self]:
            if l.is_resolved():
                continue

            l.x = self.x
            l.y = self.y
            l.propagate()

    def resolve(self):
        if self.is_resolved():
            return self.x, self.y

        x, y = resolve(self, self.ref_name)

        self.x = x + self.dx
        self.y = y + self.dy

        self.propagate()
        return self.x, self.y

    def __repr__(self) -> str:
        return f"{self.name} ref {self.dx},{self.dy} from {self.ref_name} = {self.x},{self.y}"


class BetweenLocation:
    def __init__(self, name, ref_name1, ref_name2):
        self.name = name
        self.ref_name1 = ref_name1
        self.ref_name2 = ref_name2
        self.x = None
        self.y = None

    def is_resolved(self):
        return self.x is not None and self.y is not None

    def is_same_as(self, location):
        if isinstance(location, BetweenLocation):
            return self.ref_name1 == location.ref_name1 and self.ref_name2 == location.ref_name2

        return False

    def reverse_engineer_values(self, l1, l2, l1_name, l2_name):
        if l1 and not l2:
            if not locations[l2_name]:
                l = Location(l2_name, l1.x + 2 * (self.x - l1.x), l1.y + 2 * (self.y - l1.y))
                locations[l2_name].append(l)
            else:
                for l in locations[l2_name]:
                    l.x = l.x + 2 * (self.x - l1.x)
                    l.y = l.y + 2 * (self.y - l1.y)
                    l.propagate()

        if not l1 and l2:
            if not locations[l1_name]:
                l = Location(l1_name, 2 * (l2.x - self.x), 2 * (l2.y - self.y))
                locations[l1_name].append(l)
            else:
                for l in locations[l1_name]:
                    l.x = 2 * (l2.x - self.x)
                    l.y = 2 * (l2.y - self.y)
                    l.propagate()

    def reverse_engineer_value(self):
        for l1 in locations[self.ref_name1]:
            if l1.is_resolved():
                if not locations[self.ref_name2]:
                    self.reverse_engineer_values(l1, None, self.ref_name1, self.ref_name2)
                else:
                    for l2 in locations[self.ref_name2]:
                        if not l2.is_resolved():
                            self.reverse_engineer_values(l1, l2, self.ref_name1, self.ref_name2)

        for l2 in locations[self.ref_name2]:
            if l2.is_resolved():
                if not locations[self.ref_name1]:
                    self.reverse_engineer_values(None, l2, self.ref_name1, self.ref_name2)
                else:
                    for l1 in locations[self.ref_name1]:
                        if not l1.is_resolved():
                            self.reverse_engineer_values(l1, l2, self.ref_name1, self.ref_name2)

    def propagate(self):
        self.reverse_engineer_value()

        if self.name in locations:
            for l in locations[self.name]:
                if l.is_resolved():
                    continue

                l.x = self.x
                l.y = self.y
                l.propagate()

        for l in thesame_locations[self]:
            if l.is_resolved():
                continue

            l.x = self.x
            l.y = self.y
            l.propagate()

    def resolve(self):
        if self.is_resolved():
            return self.x, self.y

        x1, y1 = resolve(self, self.ref_name1)
        x2, y2 = resolve(self, self.ref_name2)

        self.x = (x1 + x2) // 2
        self.y = (y1 + y2) // 2

        self.propagate()
        return self.x, self.y

    def __repr__(self) -> str:
        return f"{self.name} between {self.ref_name1} and {self.ref_name2} = {self.x},{self.y}"


locations = defaultdict(lambda: [])
all_locations = []
for line in data.strip().split("\n"):
    found = re.findall(r"(\w+) is at (\d+),(\d+)", line)
    if found:
        name = found[0][0]
        x = int(found[0][1])
        y = int(found[0][2])
        location = Location(name, x, y)
        locations[name].append(location)
        all_locations.append(location)
        continue

    found = re.findall(r"(\w+) is ([-+]\d+),([-+]\d+) from (\w+)", line)
    if found:
        name = found[0][0]
        dx = int(found[0][1])
        dy = int(found[0][2])
        ref = found[0][3]
        location = RefLocation(name, dx, dy, ref)
        locations[found[0][0]].append(location)
        all_locations.append(location)
        continue

    found = re.findall(r"(\w+) is between (\w+) and (\w+)", line)
    if found:
        name = found[0][0]
        ref1 = found[0][1]
        ref2 = found[0][2]
        location = BetweenLocation(name, ref1, ref2)
        locations[name].append(location)
        all_locations.append(location)
        continue

thesame_locations = defaultdict(lambda: [])
for l1 in all_locations:
    for l2 in all_locations:
        if l1.is_same_as(l2):
            if l2 not in thesame_locations[l1]:
                thesame_locations[l1].append(l2)
            if l1 not in thesame_locations[l2]:
                thesame_locations[l2].append(l1)


def part1():
    print(locations["SHOVEL"][0].resolve())


def part2():
    print(locations["X"][0].resolve())


# part1()
part2()
