import math
from collections import deque

data1 = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

data2 = """
1-2,6
2-1,3,7
3-2,4,8
4-3,5,9
5-4,10
6-1,7,11
7-2,6,8,12
8-3,7,9,13
9-4,8,10,14
10-5,9,15
11-6,12,16
12-7,11,13,17
13-8,12,14,18
14-9,13,15,19
15-10,14,20
16-11,17,21
17-12,16,18,22
18-13,17,19,23
19-14,18,20,24
20-15,19,25
21-16,22
22-17,21,23
23-18,22,24
24-19,23,25
25-20,24
"""

#  1 —  2 —  3 —  4 —  5
#  |    |    |    |    |
#  6 —  7 —  8 —  9 — 10
#  |    |    |    |    |
# 11 — 12 — 13 — 14 — 15
#  |    |    |    |    |
# 16 — 17 — 18 — 19 — 20
#  |    |    |    |    |
# 21 — 22 — 23 — 24 — 25


with open("./resources/day6.txt") as f:
    data = f.read()


class Light:
    def __init__(self, id):
        self.id = id
        self.connected = set()
        self.coordinates = None

    def connect(self, other_light):
        self.connected.add(other_light)
        other_light.connected.add(self)

    def remove(self):
        for other_light in self.connected:
            other_light.connected.remove(self)

        self.connected = set()

    def __repr__(self) -> str:
        return f"{self.id}-{self.coordinates}"


def load_lights():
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

    lights[1].coordinates = (47, 30)
    lights[2].coordinates = (29, 59)
    lights[3].coordinates = (56, 35)

    return lights


def part1():
    lights = load_lights()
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


def connected(id, ids, lights):
    connected_ids = [light.id for light in lights[id].connected]
    return list(set(connected_ids).intersection(ids))


def find_perimeter_ids(id, ids, lights, perimeter_ids=deque([])):
    perimeter_ids.append(id)
    for other_id in connected(id, ids, lights):
        if other_id not in perimeter_ids:
            find_perimeter_ids(other_id, ids, lights, perimeter_ids)

    return perimeter_ids


def rotate(grid):
    size = len(grid)
    rotated_grid = []
    for _ in range(size):
        rotated_grid.append([None] * size)

    for y in range(size):
        for x in range(size):
            rotated_grid[x][size - 1 - y] = grid[y][x]

    return rotated_grid


def is_valid(lights):
    return lights[1].coordinates == (47, 30) \
        and lights[2].coordinates == (29, 59) \
        and lights[3].coordinates == (56, 35)


def find_coords(grid, id):
    size = len(grid)
    for y in range(size):
        for x in range(size):
            if grid[y][x] == id:
                return y, x

    raise "not found!!!"


def fill_coords(grid, lights):
    (gy, gx) = find_coords(grid, 1)
    (ly, lx) = lights[1].coordinates

    dy = ly - gy
    dx = lx - gx

    size = len(grid)
    for y in range(size):
        for x in range(size):
            id = grid[y][x]
            light = lights[id]
            light.coordinates = (y + dy, x + dx)


def find_next_id(lights, adj_ids, perimeter_ids):
    for id in perimeter_ids:
        connected_ids = set([light.id for light in lights[id].connected])
        if adj_ids.issubset(connected_ids):
            perimeter_ids.remove(id)
            return id

    raise "cannot find next!!!"


def part2():
    lights = load_lights()
    original_lights = load_lights()

    grid_size = int(math.sqrt(len(original_lights)))
    grid = []
    for j in range(grid_size):
        row = [0] * grid_size
        grid.append(row)

    level = 0  # most outer level
    coords = {}
    while len(lights) > 1:
        outer = set()
        ids = set()
        corners = []
        for light in lights.values():
            if len(light.connected) == 2:
                outer.add(light)
                corners.append(light.id)
                ids.add(light.id)
            elif len(light.connected) == 3:
                outer.add(light)
                ids.add(light.id)

        for light in outer:
            light.remove()
            del lights[light.id]

        x = level
        y = level
        top_left_corner_id = None
        if level == 0:
            top_left_corner_id = corners[0]
        else:
            up_id = coords[(y - 1, x)]
            left_id = coords[(y, x - 1)]
            for corner_id in corners:
                connected_ids = [light.id for light in original_lights[corner_id].connected]
                if up_id in connected_ids and left_id in connected_ids:
                    top_left_corner_id = corner_id
                    break

        perimeter_ids = find_perimeter_ids(top_left_corner_id, ids, original_lights)
        current_length = grid_size - 2 * level - 1
        for (dy, dx) in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            for _ in range(current_length):
                if level == 0:
                    grid[y][x] = perimeter_ids.popleft()
                else:
                    adj_ids = [grid[y - 1][x], grid[y + 1][x], grid[y][x - 1], grid[y][x + 1]]
                    adj_ids = set([id for id in adj_ids if id != 0])
                    grid[y][x] = find_next_id(original_lights, adj_ids, perimeter_ids)

                coords[(y, x)] = grid[y][x]
                x += dx
                y += dy

        level += 1

    top_left_corner_id = list(lights.values())[0].id
    grid[grid_size // 2][grid_size // 2] = top_left_corner_id
    coords[(grid_size // 2, grid_size // 2)] = top_left_corner_id

    lights = load_lights()
    while True:
        grid = rotate(grid)
        fill_coords(grid, lights)
        if is_valid(lights):
            break

    print(f"{lights[2026].coordinates[0]},{lights[2026].coordinates[1]}")


part1()
part2()
