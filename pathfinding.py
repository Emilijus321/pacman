# ─────────────────────────────────────────────────────────────
#  KELIO PAIEŠKOS ALGORITMAI  –  A* ir BFS
# ─────────────────────────────────────────────────────────────
import heapq
from collections import deque

from constants import ROWS, COLS


def heuristic(a, b):
    """
    Manheteno atstumo heuristika A* algoritmui.
    Idealiai tinka tinklelio žemėlapiams, kur judama
    tik 4 kryptimis (be įstrižainių).
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grid, start, goal, allow_door=False):
    """
    A* kelio paieškos algoritmas ant 2D tinklelio.

    Algoritmas naudoja priority queue (min-heap). Kiekvienas
    mazgas turi kainą g (tikras kelias nuo pradžios) ir
    heuristinę vertę h (Manhattan atstumas iki tikslo).
    Mazgai plečiami prioriteto tvarka pagal f = g + h.

    Parametrai:
        grid       : 2D sąrašas su celės reikšmėmis
        start      : (eilutė, stulpelis) – pradžia
        goal       : (eilutė, stulpelis) – tikslas
        allow_door : ar leidžiama eiti pro dvasių duris (celė=4)

    Grąžina: kelio celių sąrašą nuo start (neįskaitant) iki goal,
             arba [] jei kelio nėra.
    """
    rows, cols = len(grid), len(grid[0])

    def passable(r, c):
        if not (0 <= r < rows and 0 <= c < cols):
            return False
        v = grid[r][c]
        if v == 1:                      # siena
            return False
        if v == 4 and not allow_door:   # dvasių durys
            return False
        return True

    # Heap elementas: (f, g, celė, kelias)
    heap = [(heuristic(start, goal), 0, start, [])]
    visited = set()

    while heap:
        f, g, current, path = heapq.heappop(heap)
        if current in visited:
            continue
        visited.add(current)
        path = path + [current]

        if current == goal:
            return path[1:]   # grąžiname be pradinės celės

        r, c = current
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (nr, nc) not in visited and passable(nr, nc):
                ng = g + 1
                nf = ng + heuristic((nr, nc), goal)
                heapq.heappush(heap, (nf, ng, (nr, nc), path))

    return []   # kelio nėra


def bfs_next_step(grid, start, goal, allow_door=False):
    """
    BFS (Pirmiausia platumu paieška) – grąžina pirmąjį žingsnį
    link tikslo. Naudojamas kaip papildymas A* algoritmui.
    """
    rows, cols = len(grid), len(grid[0])

    def passable(r, c):
        if not (0 <= r < rows and 0 <= c < cols):
            return False
        v = grid[r][c]
        if v == 1:
            return False
        if v == 4 and not allow_door:
            return False
        return True

    queue = deque([(start, [])])
    visited = {start}

    while queue:
        pos, path = queue.popleft()
        if pos == goal:
            return path[0] if path else start
        r, c = pos
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (nr, nc) not in visited and passable(nr, nc):
                visited.add((nr, nc))
                queue.append(((nr, nc), path + [(nr, nc)]))
    return start
