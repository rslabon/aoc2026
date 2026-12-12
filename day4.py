data = """
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""

with open("./resources/day4.txt") as f:
    data = f.read()


def replace(barcode, prefix):
    tmp = barcode
    k = 0
    while starts_with(tmp, prefix):
        k += 1
        tmp = tmp[len(prefix):]

    return k


def starts_with(barcode, prefix):
    if len(barcode) < len(prefix) or len(prefix) == 0:
        return False

    for i in range(len(prefix)):
        if prefix[i] == "?" or barcode[i] == "?":
            continue
        if prefix[i] != barcode[i]:
            return False

    return True


def validate(barcode, prefix):
    question_mark_to_char = {}
    tmp = barcode
    while len(tmp) > 0:
        size = min(len(tmp), len(prefix))
        for i in range(size):
            prefix_char = prefix[i]
            barcode_char = tmp[i]
            if prefix_char == "?" and barcode_char != "?":
                if i in question_mark_to_char and question_mark_to_char[i] != barcode_char:
                    return False

                question_mark_to_char[i] = barcode_char

        tmp = tmp[size:]

    return True


def min_instructions(barcode):
    for i in range(1, len(barcode)):
        prefix = barcode[0:i]
        k = replace(barcode, prefix)

        if starts_with(prefix * (k + 1), barcode) and validate(barcode, prefix):
            return len(prefix)

    return len(barcode)


def part1():
    total = 0
    for barcode in data.strip().split("\n"):
        total += min_instructions(barcode)

    print(total)


def part2():
    barcode = "".join(data.strip().split("\n"))
    total = min_instructions(barcode)
    print(total)


part1()
part2()
