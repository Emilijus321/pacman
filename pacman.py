try:
    import pygame
except ImportError:
    print("=" * 55)
    print("KLAIDA: pygame biblioteka neinstaliuota!")
    print()
    print("Paleiskite terminale:")
    print("    pip install pygame")
    print()
    print("Arba paspauskite Ctrl+` VS Code ir veskite:")
    print("    pip install pygame")
    print("=" * 55)
    input("Paspauskite Enter norėdami uždaryti...")
    raise SystemExit(1)

import sys
import heapq
import random
import math
from enum import Enum
from collections import deque

# ─────────────────────────────────────────────────────────────
#  KONSTANTOS
# ─────────────────────────────────────────────────────────────
CELL_SIZE = 24
COLS      = 28
ROWS      = 31
WIDTH     = COLS * CELL_SIZE
HEIGHT    = ROWS * CELL_SIZE + 60   # vieta HUD juostai
FPS       = 60

# Spalvos
BLACK  = (0,   0,   0)
BLUE   = (33,  33, 222)
DBLUE  = (0,   0, 140)
WHITE  = (255, 255, 255)
YELLOW = (255, 255,   0)
RED    = (255,   0,   0)
PINK   = (255, 184, 255)
CYAN   = (0,   255, 255)
ORANGE = (255, 184,  82)
DGRAY  = (50,  50,  50)
SCARED = (0,   0,  200)
GOLD   = (255, 215,   0)
GREEN  = (0,   200,   0)

# ─────────────────────────────────────────────────────────────
#  ŽEMĖLAPIS
#  0 = taškas   1 = siena    2 = tuščia
#  3 = galia    4 = dvasių durys
# ─────────────────────────────────────────────────────────────
ORIGINAL_MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,3,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,3,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,0,1],
    [1,0,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,0,1,1,1,1,1,2,1,1,2,1,1,1,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,1,1,1,2,1,1,2,1,1,1,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,2,2,2,2,2,2,2,2,2,2,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,2,1,1,1,4,4,1,1,1,2,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,2,1,2,2,2,2,2,2,1,2,1,1,0,1,1,1,1,1,1],
    [2,2,2,2,2,2,0,2,2,2,1,2,2,2,2,2,2,1,2,2,2,0,2,2,2,2,2,2],
    [1,1,1,1,1,1,0,1,1,2,1,2,2,2,2,2,2,1,2,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,2,2,2,2,2,2,2,2,2,2,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1],
    [1,1,1,1,1,1,0,1,1,2,1,1,1,1,1,1,1,1,2,1,1,0,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,0,1,1,1,1,0,1,1,1,1,1,0,1,1,0,1,1,1,1,1,0,1,1,1,1,0,1],
    [1,3,0,0,1,1,0,0,0,0,0,0,0,2,2,0,0,0,0,0,0,0,1,1,0,0,3,1],
    [1,1,1,0,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,0,1,1,1],
    [1,1,1,0,1,1,0,1,1,0,1,1,1,1,1,1,1,1,0,1,1,0,1,1,0,1,1,1],
    [1,0,0,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,1,1,0,0,0,0,0,0,1],
    [1,0,1,1,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,1,1,0,1],
    [1,0,1,1,1,1,1,1,1,1,1,1,0,1,1,0,1,1,1,1,1,1,1,1,1,1,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

# ─────────────────────────────────────────────────────────────
#  FSM BŪSENOS
# ─────────────────────────────────────────────────────────────
class GhostState(Enum):
    CHASE      = "chase"       # Vejasi Pacman
    SCATTER    = "scatter"     # Bėga į savo kampą
    FRIGHTENED = "frightened"  # Išsigandusi – bėga atsitiktinai
    EATEN      = "eaten"       # Suvalgytos akys – grįžta namo
    HOUSE      = "house"       # Laukia dvasių namuose

class GhostName(Enum):
    BLINKY = "Blinky"   # Raudonas – tiesiogiai vejasi
    PINKY  = "Pinky"    # Rožinis  – puola 4 žingsniai į priekį
    INKY   = "Inky"     # Žydras   – flankas (naudoja Blinky poziciją)
    CLYDE  = "Clyde"    # Oranžinis – drovus

# ─────────────────────────────────────────────────────────────
#  A* ALGORITMAS
# ─────────────────────────────────────────────────────────────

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

# ─────────────────────────────────────────────────────────────
#  DVASIOS KLASĖ
# ─────────────────────────────────────────────────────────────

class Ghost:
    """
    Dvasia su FSM (Galutinis Būsenų Automatas) ir A* kelio paieška.

    Būsenų diagrama:
        HOUSE ──(laikmatis baigiasi)──> CHASE
        CHASE ──(global scatter)──────> SCATTER
        SCATTER ──(global chase)──────> CHASE
        CHASE/SCATTER ──(galia)───────> FRIGHTENED
        FRIGHTENED ──(baigiasi)───────> CHASE/SCATTER
        CHASE/SCATTER ──(suvalgytas)─> EATEN
        EATEN ──(pasiekia namus)──────> CHASE/SCATTER
    """

    SCATTER_TARGETS = {
        GhostName.BLINKY: (0, COLS - 1),    # Viršutinis dešinys kampas
        GhostName.PINKY:  (0, 0),           # Viršutinis kairys kampas
        GhostName.INKY:   (ROWS - 1, COLS - 1), # Apatinis dešinys
        GhostName.CLYDE:  (ROWS - 1, 0),    # Apatinis kairys
    }
    COLORS = {
        GhostName.BLINKY: RED,
        GhostName.PINKY:  PINK,
        GhostName.INKY:   CYAN,
        GhostName.CLYDE:  ORANGE,
    }
    HOUSE_EXIT = (11, 13)   # Celė virš dvasių namų durų

    def __init__(self, name, start_row, start_col, grid):
        self.name       = name
        self.start_row  = start_row
        self.start_col  = start_col
        self.row        = start_row
        self.col        = start_col
        self.grid       = grid
        self.state      = GhostState.HOUSE
        self.color      = self.COLORS[name]
        self.dir        = (0, 0)

        # Judėjimo laikmatai
        self.move_timer      = 0
        self.move_interval   = 8    # kadrų tarp žingsnių
        self.frightened_timer    = 0
        self.frightened_duration = 360  # 6 sek. @ 60fps
        self.house_timer  = random.randint(60, 180)

        # Pikselių pozicija (sklandusis judėjimas)
        self.px = start_col * CELL_SIZE + CELL_SIZE // 2
        self.py = start_row * CELL_SIZE + CELL_SIZE // 2

        # Ar dvasia jau išėjo iš namų
        self.has_exited = False

    def reset(self):
        self.row   = self.start_row
        self.col   = self.start_col
        self.px    = self.col * CELL_SIZE + CELL_SIZE // 2
        self.py    = self.row * CELL_SIZE + CELL_SIZE // 2
        self.state = GhostState.HOUSE
        self.dir   = (0, 0)
        self.house_timer      = random.randint(60, 180)
        self.frightened_timer = 0
        self.has_exited       = False

    # ── Taikinio parinkimas ─────────────────────────────────────────────────

    def get_target(self, pac_r, pac_c, pac_dir, blinky_r, blinky_c):
        """
        Kiekviena dvasia turi unikalią taikinio parinkimo logiką
        pagal originalaus Pac-Man žaidimo specifikaciją.
        """
        if self.state == GhostState.SCATTER:
            return self.SCATTER_TARGETS[self.name]

        if self.state == GhostState.FRIGHTENED:
            # Atsitiktinis kaimynas
            neighbors = [
                (self.row + dr, self.col + dc)
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                if (0 <= self.row+dr < ROWS and 0 <= self.col+dc < COLS
                    and self.grid[self.row+dr][self.col+dc] not in (1, 4))
            ]
            return random.choice(neighbors) if neighbors else (self.row, self.col)

        if self.state == GhostState.EATEN:
            return (self.start_row, self.start_col)

        # ── CHASE personalybės ──────────────────────────────────────────────

        if self.name == GhostName.BLINKY:
            # Tiesioginis vejimasis – taikinis yra pati Pacman celė
            return (pac_r, pac_c)

        elif self.name == GhostName.PINKY:
            # Pasala – 4 žingsniai į priekį nuo Pacman
            dr, dc = pac_dir if pac_dir != (0, 0) else (0, 1)
            return (
                max(0, min(ROWS-1, pac_r + 4*dr)),
                max(0, min(COLS-1, pac_c + 4*dc))
            )

        elif self.name == GhostName.INKY:
            # Flankas – naudoja Blinky poziciją vektoriui
            # 1. Randa tašką 2 žingsniai į priekį nuo Pacman (ašis)
            # 2. Dvigubina vektorių nuo Blinky iki ašies
            dr, dc = pac_dir if pac_dir != (0, 0) else (0, 1)
            pivot_r = pac_r + 2*dr
            pivot_c = pac_c + 2*dc
            tr = pivot_r + (pivot_r - blinky_r)
            tc = pivot_c + (pivot_c - blinky_c)
            return (
                max(0, min(ROWS-1, tr)),
                max(0, min(COLS-1, tc))
            )

        elif self.name == GhostName.CLYDE:
            # Drovus – vejasi iš toli, bet bėga kai arti (< 8 celių)
            dist = heuristic((self.row, self.col), (pac_r, pac_c))
            if dist > 8:
                return (pac_r, pac_c)
            else:
                return self.SCATTER_TARGETS[GhostName.CLYDE]

        return (pac_r, pac_c)

    # ── Judėjimo logika ─────────────────────────────────────────────────────

    def _in_house_zone(self):
        """Patikrina ar dvasia yra dvasių namų zonoje."""
        return 11 <= self.row <= 16 and 9 <= self.col <= 18

    def update(self, pac_r, pac_c, pac_dir, blinky_r, blinky_c, global_state):
        self.move_timer += 1
        speed = self.move_interval

        # Išsigandimo laikmatis
        if self.state == GhostState.FRIGHTENED:
            self.frightened_timer -= 1
            if self.frightened_timer <= 0:
                self.state = global_state
                self.has_exited = True
            speed = self.move_interval + 4   # lėčiau kai išsigandusi

        # ── HOUSE būsena ────────────────────────────────────────────────────
        if self.state == GhostState.HOUSE:
            self.house_timer -= 1
            if self.house_timer <= 0:
                self.state = GhostState.CHASE

            # Naviguoja link namų išėjimo naudojant A* su allow_door=True
            if self.move_timer % speed == 0:
                path = astar(self.grid, (self.row, self.col),
                             self.HOUSE_EXIT, allow_door=True)
                if path:
                    nr, nc = path[0]
                    self.dir = (nr - self.row, nc - self.col)
                    self.row, self.col = nr, nc
                if (self.row, self.col) == self.HOUSE_EXIT:
                    self.has_exited = True

            self._smooth_move()
            return

        # ── EATEN būsena – greitas grįžimas ────────────────────────────────
        if self.state == GhostState.EATEN:
            speed = 2
            if (self.row, self.col) == (self.start_row, self.start_col):
                self.state = global_state
                self.has_exited = True
                return

        # ── CHASE / SCATTER / FRIGHTENED judėjimas ──────────────────────────
        if self.move_timer % speed == 0:
            # Leidžiame eiti pro duris jei dvasia dar namų zonoje
            allow_door = (
                self.state == GhostState.EATEN or
                (not self.has_exited and self._in_house_zone())
            )

            if self.state == GhostState.FRIGHTENED:
                # Atsitiktinis kaimyninis žingsnis
                neighbors = [
                    (self.row+dr, self.col+dc)
                    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                    if (0 <= self.row+dr < ROWS and 0 <= self.col+dc < COLS
                        and self.grid[self.row+dr][self.col+dc] not in (1, 4))
                ]
                if neighbors:
                    nr, nc = random.choice(neighbors)
                    self.dir = (nr - self.row, nc - self.col)
                    self.row, self.col = nr, nc
            else:
                # A* paieška iki taikinio
                target = self.get_target(pac_r, pac_c, pac_dir,
                                         blinky_r, blinky_c)
                nxt = bfs_next_step(self.grid, (self.row, self.col),
                                    target, allow_door=allow_door)
                if nxt != (self.row, self.col):
                    self.dir = (nxt[0] - self.row, nxt[1] - self.col)
                    self.row, self.col = nxt
                    if not self._in_house_zone():
                        self.has_exited = True

            # Tunelio perėjimas (kairė ↔ dešinė)
            self.col = self.col % COLS

        self._smooth_move()

    def _smooth_move(self):
        """Interpoliuoja pikselių poziciją sklandžiam judėjimui."""
        tx = self.col * CELL_SIZE + CELL_SIZE // 2
        ty = self.row * CELL_SIZE + CELL_SIZE // 2
        self.px += (tx - self.px) * 0.25
        self.py += (ty - self.py) * 0.25

    def frighten(self):
        """Perjungia į FRIGHTENED būseną (kai Pacman suvalgo galią)."""
        if self.state not in (GhostState.HOUSE, GhostState.EATEN):
            self.state = GhostState.FRIGHTENED
            self.frightened_timer = self.frightened_duration

    def eat(self):
        """Perjungia į EATEN būseną (kai Pacman suvalgo išsigandusią dvasią)."""
        self.state = GhostState.EATEN
        self.frightened_timer = 0

    def draw(self, surface):
        cx, cy = int(self.px), int(self.py)
        r = CELL_SIZE // 2 - 1

        if self.state == GhostState.FRIGHTENED:
            flash = (self.frightened_timer < 120 and
                     (self.frightened_timer // 15) % 2 == 0)
            body_color = WHITE  if flash else SCARED
            eye_color  = RED    if flash else WHITE
        elif self.state == GhostState.EATEN:
            # Piešiame tik akis
            for ex, ey in [(cx-4, cy-2), (cx+4, cy-2)]:
                pygame.draw.circle(surface, WHITE, (ex, ey), 4)
                pygame.draw.circle(surface, BLUE,  (ex, ey), 2)
            return
        else:
            body_color = self.color
            eye_color  = WHITE

        # Kūnas: pusapskritimas + stačiakampis
        pygame.draw.circle(surface, body_color, (cx, cy - 1), r)
        pygame.draw.rect(surface, body_color, (cx - r, cy - 1, r * 2, r))

        # Banguotas apačia
        w_pts = []
        steps = 6
        for i in range(steps + 1):
            wx = cx - r + i * (r * 2 // steps)
            wy = (cy + r - 2) if i % 2 == 0 else (cy + r - 6)
            w_pts.append((wx, wy))
        w_pts = [(cx - r, cy - 1)] + w_pts + [(cx + r, cy - 1)]
        pygame.draw.polygon(surface, body_color, w_pts)

        # Akys
        for ex, ox in [(-4, -3), (4, 5)]:
            pygame.draw.circle(surface, eye_color, (cx + ex, cy - 2), 4)
            pygame.draw.circle(surface, BLACK,     (cx + ox, cy - 1), 2)

# ─────────────────────────────────────────────────────────────
#  PACMAN KLASĖ
# ─────────────────────────────────────────────────────────────

class Pacman:
    START_ROW, START_COL = 23, 13

    def __init__(self):
        self.row = self.START_ROW
        self.col = self.START_COL
        self.px  = self.col * CELL_SIZE + CELL_SIZE // 2
        self.py  = self.row * CELL_SIZE + CELL_SIZE // 2
        self.dir      = (0, 0)
        self.next_dir = (0, 0)
        self.mouth_angle = 45
        self.mouth_dir   = -1
        self.move_timer    = 0
        self.move_interval = 6

    def reset(self):
        self.row = self.START_ROW
        self.col = self.START_COL
        self.px  = self.col * CELL_SIZE + CELL_SIZE // 2
        self.py  = self.row * CELL_SIZE + CELL_SIZE // 2
        self.dir      = (0, 0)
        self.next_dir = (0, 0)

    def update(self, grid):
        self.move_timer += 1

        # Burnos animacija
        self.mouth_angle += 5 * self.mouth_dir
        if self.mouth_angle <= 0 or self.mouth_angle >= 45:
            self.mouth_dir *= -1

        if self.move_timer % self.move_interval == 0:
            # Bandome buferinę kryptį
            nr = self.row + self.next_dir[0]
            nc = self.col + self.next_dir[1]
            if (0 <= nr < ROWS and 0 <= nc < COLS and
                    grid[nr][nc] not in (1, 4)):
                self.dir = self.next_dir

            # Judame dabartine kryptimi
            nr = self.row + self.dir[0]
            nc = (self.col + self.dir[1]) % COLS   # tunelis
            if 0 <= nr < ROWS and grid[nr][nc] not in (1, 4):
                self.row, self.col = nr, nc

        # Sklandus pikselių judėjimas (interpoliacija)
        tx = self.col * CELL_SIZE + CELL_SIZE // 2
        ty = self.row * CELL_SIZE + CELL_SIZE // 2
        self.px += (tx - self.px) * 0.35
        self.py += (ty - self.py) * 0.35

    def draw(self, surface):
        cx, cy = int(self.px), int(self.py)
        r = CELL_SIZE // 2 - 1
        angle_map = {
            (0, -1): 180, (0, 1): 0,
            (-1, 0): 90,  (1, 0): 270, (0, 0): 0
        }
        rot = angle_map.get(self.dir, 0)
        a0 = math.radians(rot + self.mouth_angle)
        a1 = math.radians(rot + 360 - self.mouth_angle)
        pts = [(cx, cy)]
        for i in range(31):
            a = a0 + (a1 - a0) * i / 30
            pts.append((cx + r * math.cos(a), cy - r * math.sin(a)))
        if len(pts) > 2:
            pygame.draw.polygon(surface, YELLOW, pts)

# ─────────────────────────────────────────────────────────────
#  ŽAIDIMO KLASĖ
# ─────────────────────────────────────────────────────────────

class Game:
    CHASE_DUR   = 420   # ~7 sek.
    SCATTER_DUR = 300   # ~5 sek.

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Pac-Man   |   AI: A* + FSM")
        self.screen   = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock    = pygame.time.Clock()
        self.font     = pygame.font.SysFont("monospace", 16, bold=True)
        self.font_big = pygame.font.SysFont("monospace", 30, bold=True)
        self.reset_game()

    # ── Inicializacija ──────────────────────────────────────────────────────

    def reset_game(self):
        self.grid = [row[:] for row in ORIGINAL_MAP]
        self.score = 0
        self.lives = 3
        self.level = 1
        self.total_dots  = sum(c in (0, 3) for row in self.grid for c in row)
        self.dots_eaten  = 0
        self.global_state = GhostState.SCATTER
        self.state_timer  = self.SCATTER_DUR
        self.scatter_count = 0
        self.game_over = False
        self.win       = False
        self.paused    = False
        self.death_timer   = 0
        self.score_popups  = []   # (tekstas, x, y, laikmatis)
        self._init_entities()

    def _init_entities(self):
        self.pacman = Pacman()
        self.ghosts = [
            Ghost(GhostName.BLINKY, 11, 13, self.grid),
            Ghost(GhostName.PINKY,  13, 13, self.grid),
            Ghost(GhostName.INKY,   13, 11, self.grid),
            Ghost(GhostName.CLYDE,  13, 15, self.grid),
        ]
        # Blinky iš karto aktyvus ir išorėje
        g = self.ghosts[0]
        g.state       = GhostState.CHASE
        g.has_exited  = True
        g.house_timer = 0
        # Likusios dvasios išeina paeiliui
        self.ghosts[1].house_timer = 120
        self.ghosts[2].house_timer = 200
        self.ghosts[3].house_timer = 280

    def reset_after_death(self):
        self.pacman.reset()
        for g in self.ghosts:
            g.reset()
        self.global_state  = GhostState.SCATTER
        self.state_timer   = self.SCATTER_DUR
        self.scatter_count = 0
        self.death_timer   = 90   # pauzė po mirties

    # ── Globalus FSM ────────────────────────────────────────────────────────

    def update_global_state(self):
        """
        Globalus Chase ↔ Scatter ciklas keičiasi visoms dvasioms vienu metu.
        Po 4 scatter fazių – nuolatinis CHASE.
        """
        self.state_timer -= 1
        if self.state_timer > 0:
            return
        if self.global_state == GhostState.SCATTER:
            self.global_state = GhostState.CHASE
            self.state_timer  = self.CHASE_DUR
        else:
            self.scatter_count += 1
            if self.scatter_count >= 4:
                self.global_state = GhostState.CHASE
                self.state_timer  = 99999
            else:
                self.global_state = GhostState.SCATTER
                self.state_timer  = self.SCATTER_DUR

    # ── Žaidimo logika ──────────────────────────────────────────────────────

    def check_eating(self):
        r, c = self.pacman.row, self.pacman.col
        cell = self.grid[r][c]
        if cell == 0:               # paprastas taškas
            self.grid[r][c] = 2
            self.score += 10
            self.dots_eaten += 1
        elif cell == 3:             # galios taškas
            self.grid[r][c] = 2
            self.score += 50
            self.dots_eaten += 1
            for g in self.ghosts:
                g.frighten()
        if self.dots_eaten >= self.total_dots:
            self.win = True

    def check_ghost_collision(self):
        """
        Susidūrimas tikrinamas tik ant tos pačios celės
        (tiksli plytelės kolizija, ne Manhattan atstumas).
        """
        combo = 200
        for g in self.ghosts:
            if g.row == self.pacman.row and g.col == self.pacman.col:
                if g.state == GhostState.FRIGHTENED:
                    g.eat()
                    self.score += combo
                    self.score_popups.append(
                        (f"+{combo}", int(g.px), int(g.py), 60))
                    combo *= 2
                elif g.state not in (GhostState.EATEN, GhostState.HOUSE):
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    else:
                        self.reset_after_death()
                    return

    # ── Pagrindinis ciklas ──────────────────────────────────────────────────

    def run(self):
        while True:
            self._handle_events()
            if self.death_timer > 0:
                self.death_timer -= 1
            elif not self.paused and not self.game_over and not self.win:
                self._update()
            self._draw()
            self.clock.tick(FPS)

    def _handle_events(self):
        DIR_KEYS = {
            pygame.K_LEFT:  (0, -1),
            pygame.K_RIGHT: (0,  1),
            pygame.K_UP:    (-1, 0),
            pygame.K_DOWN:  (1,  0),
        }
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in DIR_KEYS:
                    self.pacman.next_dir = DIR_KEYS[event.key]
                elif event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_r:
                    self.reset_game()
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()

    def _update(self):
        self.update_global_state()
        self.pacman.update(self.grid)
        self.check_eating()

        blinky = self.ghosts[0]
        for g in self.ghosts:
            g.update(
                self.pacman.row, self.pacman.col, self.pacman.dir,
                blinky.row, blinky.col,
                self.global_state
            )
        self.check_ghost_collision()

        self.score_popups = [
            (t, x, y, timer - 1)
            for t, x, y, timer in self.score_popups
            if timer > 0
        ]

    # ── Piešimas ────────────────────────────────────────────────────────────

    def _draw(self):
        self.screen.fill(BLACK)
        self._draw_grid()
        self._draw_dots()
        for g in self.ghosts:
            g.draw(self.screen)
        self.pacman.draw(self.screen)
        self._draw_hud()
        self._draw_popups()

        if self.game_over:
            self._draw_overlay("GAME OVER  [R] iš naujo", RED)
        elif self.win:
            self._draw_overlay("LAIMĖJAI!  [R] iš naujo", GOLD)
        elif self.paused:
            self._draw_overlay("PAUZĖ  [P] tęsti", WHITE)

        pygame.display.flip()

    def _draw_grid(self):
        for r in range(ROWS):
            for c in range(COLS):
                x, y = c * CELL_SIZE, r * CELL_SIZE
                cell = self.grid[r][c]
                if cell == 1:
                    pygame.draw.rect(self.screen, BLUE,
                                     (x, y, CELL_SIZE, CELL_SIZE))
                    pygame.draw.rect(self.screen, DBLUE,
                                     (x+1, y+1, CELL_SIZE-2, CELL_SIZE-2))
                elif cell == 4:
                    pygame.draw.rect(self.screen, PINK,
                                     (x, y + CELL_SIZE//2 - 1, CELL_SIZE, 3))

    def _draw_dots(self):
        t = pygame.time.get_ticks()
        for r in range(ROWS):
            for c in range(COLS):
                cell = self.grid[r][c]
                x = c * CELL_SIZE + CELL_SIZE // 2
                y = r * CELL_SIZE + CELL_SIZE // 2
                if cell == 0:
                    pygame.draw.circle(self.screen, WHITE, (x, y), 2)
                elif cell == 3:
                    pulse = int(4 + 2 * math.sin(t / 200))
                    pygame.draw.circle(self.screen, WHITE, (x, y), pulse)

    def _draw_hud(self):
        y = ROWS * CELL_SIZE + 8

        # Taškai
        self.screen.blit(
            self.font.render(f"TAŠKAI: {self.score}", True, WHITE), (8, y))

        # Gyvybės
        self.screen.blit(
            self.font.render("♥", True, RED), (WIDTH//2 - 80, y))
        for i in range(self.lives):
            pygame.draw.circle(self.screen, YELLOW,
                                (WIDTH//2 - 50 + i * 22, y + 8), 7)

        # Lygis
        self.screen.blit(
            self.font.render(f"LYG {self.level}", True, GOLD), (WIDTH-65, y))

        # AI būsena
        sc = {GhostState.CHASE: RED, GhostState.SCATTER: GREEN}
        sc = sc.get(self.global_state, WHITE)
        self.screen.blit(
            self.font.render(
                f"AI: {self.global_state.value.upper()}", True, sc),
            (8, y + 22))

        # Valdymo pagalba
        hint = self.font.render(
            "[←↑↓→] judėti   [P] pauzė   [R] iš naujo   [ESC] išeiti",
            True, DGRAY)
        self.screen.blit(hint, (WIDTH//2 - hint.get_width()//2, y + 22))

    def _draw_popups(self):
        for text, x, y, timer in self.score_popups:
            surf = self.font.render(text, True, GOLD)
            surf.set_alpha(min(255, timer * 5))
            self.screen.blit(surf, (x, y - (60 - timer)))

    def _draw_overlay(self, msg, color):
        ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 160))
        self.screen.blit(ov, (0, 0))
        surf = self.font_big.render(msg, True, color)
        self.screen.blit(surf,
            (WIDTH//2 - surf.get_width()//2, HEIGHT//2 - 18))

# ─────────────────────────────────────────────────────────────
#  PALEIDIMAS
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    game = Game()
    game.run()
