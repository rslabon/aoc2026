from collections import Counter

with open("./resources/day1.txt") as f:
    data = f.read().strip()

ids = [int(id) for id in data.split("\n")]
c = Counter(ids)
most_common = c.most_common()


def part1():
    print(most_common[0][0] * most_common[1][0] * most_common[2][0])


def part2():
    print(most_common[-1][0] * most_common[-2][0] * most_common[-3][0])


part1()
part2()
