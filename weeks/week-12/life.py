def form(sleep, tasks):
    hp = sleep - tasks
    if hp <= 0:
        return "GHOST"
    if hp < 4:
        return "BROCCOLI"
    return "LEGEND"

for sleep in [2, 5, 8]:
    print(form(sleep, 3))
