import re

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


class Location:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def resolve(self, locations):
        return self.x, self.y

    def __repr__(self) -> str:
        return f"{self.x},{self.y}"


class RefLocation:
    def __init__(self, dx, dy, location_id):
        self.dx = dx
        self.dy = dy
        self.location_id = location_id
        self.x = None
        self.y = None

    def resolve(self, locations):
        if self.x is not None:
            return self.x, self.y

        x, y = locations[self.location_id].resolve(locations)
        self.x = x + self.dx
        self.y = y + self.dy
        return self.x, self.y

    def __repr__(self) -> str:
        return f"ref {self.dx},{self.dy} from {self.location_id} = {self.x},{self.y}"


class BetweenLocation:
    def __init__(self, location_id1, location_id2):
        self.location_id1 = location_id1
        self.location_id2 = location_id2
        self.x = None
        self.y = None

    def resolve(self, locations):
        if self.x is not None:
            return self.x, self.y

        x1, y1 = locations[self.location_id1].resolve(locations)
        x2, y2 = locations[self.location_id2].resolve(locations)
        self.x = (x1 + x2) // 2
        self.y = (y1 + y2) // 2
        return self.x, self.y

    def __repr__(self) -> str:
        return f"between {self.location_id1} and {self.location_id2} = {self.x},{self.y}"


locations = {}
for line in data.strip().split("\n"):
    found = re.findall(r"(\w+) is at (\d+),(\d+)", line)
    if found:
        locations[found[0][0]] = Location(int(found[0][1]), int(found[0][2]))
        continue

    found = re.findall(r"(\w+) is ([-+]\d+),([-+]\d+) from (\w+)", line)
    if found:
        locations[found[0][0]] = RefLocation(int(found[0][1]), int(found[0][2]), found[0][3])
        continue

    found = re.findall(r"(\w+) is between (\w+) and (\w+)", line)
    if found:
        locations[found[0][0]] = BetweenLocation(found[0][1], found[0][2])
        continue


def part1():
    print(locations["SHOVEL"].resolve(locations))


part1()
