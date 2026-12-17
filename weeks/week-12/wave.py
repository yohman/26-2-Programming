from time import sleep

def wave(pos):
    if pos == 9:
        return "\\o/" * 9
    left = "_o_" * pos
    right = "_o_" * (8 - pos)
    return left + "\\o/" + right

# 1人ずつ手を上げ、最後は全員で
for n in range(10):
    print("\r" + wave(n), end="", flush=True)
    sleep(0.2)
print()
