from itertools import product

buttons = ["9", "*9", "/2", "1->9", "oct", "bksp"]
buttons = ["4", "*9", "6", "/2", "1->9", "*7", "0->9", "oct", "bksp"]


# [A]: When pressed, appends A to the displayed value. (If the displayed value was 0, it is replaced with A instead.) So, if the screen currently shows 0, pushing [3] once would change the value to 3, and pushing it a second time would change the value to 33.
def number(display_value, button):
    value = int(button)
    if display_value == 0:
        return value
    else:
        return int(f"{display_value}{value}")


# [*A]: When pressed, multiplies the displayed value by A. If the screen currently shows 0, pushing [*11] once would leave the value as 0; if the screen currently shows 123, pushing [*11] would change the value to 1353.
def multiple(display_value, button):
    value = int(button[1:])
    return display_value * value


# [/A]: When pressed, divides the displayed value by A, rounded down. If the screen currently shows 118, pushing [/7] would change the value to 16; pushing [/7] again would change the value to 2.
def divide(display_value, button):
    value = int(button[1:])
    return display_value // value


# [A->B]: When pressed, replaces all instances of A in the displayed value with B. If the screen currently shows 101, pushing [1->8] would change the value to 808. If the screen currently shows 0, pushing [0->8] would change the value to 8.
def replace(display_value, button):
    A = button[0]
    B = button[3]
    return int(f"{display_value}".replace(A, B))


# [oct]: When pressed, replaces the displayed value with the digits of its octal representation. If the screen currently shows 123, pushing [oct] would change the value to 173; pushing [oct] a second time would change the value to 255.
def octal(display_value):
    return int(oct(display_value)[2:])


# [bksp]: When pressed, removes the rightmost digit of the displayed value. (If the displayed value only had one digit, the value becomes 0 instead.) If the screen currently shows 26, pushing [bksp] would change the value to 2; pushing [bksp] a second time would change the value to 0, and pushing [bksp] again would leave the value as 0.
def bksp(display_value):
    if display_value == 0:
        return 0
    s = f"{display_value}"
    if len(s) == 1:
        return 0

    return int(s[0:-1])


def push(display_value, buttons):
    for b in buttons:
        if b.startswith("*"):
            display_value = multiple(display_value, b)
        elif b.startswith("/"):
            display_value = divide(display_value, b)
        elif "->" in b:
            display_value = replace(display_value, b)
        elif b == "oct":
            display_value = octal(display_value)
        elif b == "bksp":
            display_value = bksp(display_value)
        else:
            display_value = number(display_value, b)

    # print("".join([f"[{b}]" for b in buttons]), display_value)

    return display_value


def part1():
    numbers = set()
    for i in range(4):
        for x in product(buttons, repeat=i):
            numbers.add(push(0, x))

    print(sum(numbers))


part1()
