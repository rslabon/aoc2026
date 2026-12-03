from collections import Counter

with open("./resources/day2.txt") as f:
    data = f.read().strip()

pattern = "roygbvroygbv"


def compute_distance(current, next):
    return pattern.index(next, pattern.index(current) + 1) - pattern.index(current)


def part1():
    program = data
    current = "r"
    distance = 0

    for next in program:
        d = compute_distance(current, next)
        distance += d
        current = next

    print(distance)


def find_next_color(current, counter):
    max_distance = float("-inf")
    next_color = None
    for color in "roygbv":
        if counter[color] > 0:
            d = compute_distance(current, color)
            if max_distance < d:
                max_distance = d
                next_color = color

    return next_color, max_distance


def part2():
    program = data
    c = Counter(program)
    current = "r"
    distance = 0

    while True:
        next_color, d = find_next_color(current, c)
        if next_color is None:
            break

        current = next_color
        distance += d
        c[next_color] -= 1

    print(distance)


part1()
part2()
