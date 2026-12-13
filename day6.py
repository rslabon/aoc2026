data = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

with open("./resources/day6.txt") as f:
    data = f.read()


class Light:
    def __init__(self, id):
        self.id = id
        self.connected = set()

    def connect(self, other_light):
        self.connected.add(other_light)
        other_light.connected.add(self)

    def remove(self):
        for other_light in self.connected:
            other_light.connected.remove(self)

        self.connected = set()

    def __repr__(self) -> str:
        return f"{self.id}"


lights = {}

for line in data.strip().split("\n"):
    left, right = line.split("-")
    right = right.split(",")
    left = int(left)
    right = [int(n) for n in right]

    left_light = lights.get(left, Light(left))
    right_lights = [lights.get(n, Light(n)) for n in right]
    for right_light in right_lights:
        left_light.connect(right_light)
        lights[left_light.id] = left_light
        lights[right_light.id] = right_light


def part1():
    while len(lights.values()) > 1:
        outer = set()
        for light in lights.values():
            if len(light.connected) == 2:
                outer.add(light)
            elif len(light.connected) == 3:
                outer.add(light)

        for light in outer:
            light.remove()
            del lights[light.id]

    print(list(lights.values())[0].id)


part1()
