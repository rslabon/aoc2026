data = """
#######
#######
#######
#######
#######
#######
#######
"""

with open("./resources/day3.txt") as f:
    data = f.read()

grid = []
for line in data.strip().split("\n"):
    row = []
    for c in line:
        row.append(c)

    grid.append(row)


def part1():
    square_count = 0
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == ".":
                continue
            for d in range(1, len(row) - x):
                if x + d >= len(grid) or y + d >= len(row):
                    break

                s0 = "#" == grid[y][x]
                s1 = "#" == grid[y][x + d]
                s2 = "#" == grid[y + d][x]
                s3 = "#" == grid[y + d][x + d]
                if s0 and s1 and s2 and s3:
                    square_count += 1

    print(square_count)


def part2():
    squares = set()
    height = len(grid)
    width = len(grid[0])
    if width != height:
        raise "No a square!!!"

    size = width
    for y in range(size):
        for x in range(size):
            i = 0
            while size - 1 - i > 0:
                current_length = size - 1 - i
                if max(y, x) + current_length > size - 1:
                    i += 1
                    continue

                cells = []
                for (dy, dx) in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                    for _ in range(current_length):
                        if grid[y][x] != ".":
                            cells.append((y, x))
                        else:
                            cells.append(None)
                        x += dx
                        y += dy

                for offset in range(current_length):
                    # checking square corners (s1,s2,s3,s4) with different offset
                    s1 = cells[offset + 0 * current_length]
                    s2 = cells[offset + 1 * current_length]
                    s3 = cells[offset + 2 * current_length]
                    s4 = cells[offset + 3 * current_length]
                    if s1 and s2 and s3 and s4:
                        squares.add(tuple(sorted([s1, s2, s3, s4])))

                i += 1

    print(len(squares))


part1()
part2()
