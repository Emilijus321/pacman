# ─────────────────────────────────────────────────────────────
#  DVASIOS KLASĖ  –  FSM + A* judėjimas
# ─────────────────────────────────────────────────────────────
import random
import pygame

from constants import (
    CELL_SIZE, COLS, ROWS,
    BLACK, BLUE, WHITE, RED, PINK, SCARED, ORANGE,
)
from enums import GhostState, GhostName
from pathfinding import astar, bfs_next_step, heuristic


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
        GhostName.BLINKY: (0, COLS - 1),        # Viršutinis dešinys kampas
        GhostName.PINKY:  (0, 0),               # Viršutinis kairys kampas
        GhostName.INKY:   (ROWS - 1, COLS - 1), # Apatinis dešinys
        GhostName.CLYDE:  (ROWS - 1, 0),        # Apatinis kairys
    }
    COLORS = {
        GhostName.BLINKY: RED,
        GhostName.PINKY:  PINK,
        GhostName.INKY:   (0, 255, 255),   # CYAN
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
        self.move_timer          = 0
        self.move_interval       = 8    # kadrų tarp žingsnių
        self.frightened_timer    = 0
        self.frightened_duration = 360  # 6 sek. @ 60fps
        self.house_timer         = random.randint(60, 180)

        # Pikselių pozicija (sklandusis judėjimas)
        self.px = start_col * CELL_SIZE + CELL_SIZE // 2
        self.py = start_row * CELL_SIZE + CELL_SIZE // 2

        # Ar dvasia jau išėjo iš namų
        self.has_exited = False

    # ── Atstatymas ─────────────────────────────────────────────────────────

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

    # ── Būsenų keitimas ────────────────────────────────────────────────────

    def frighten(self):
        """Perjungia į FRIGHTENED būseną (kai Pacman suvalgo galią)."""
        if self.state not in (GhostState.HOUSE, GhostState.EATEN):
            self.state = GhostState.FRIGHTENED
            self.frightened_timer = self.frightened_duration

    def eat(self):
        """Perjungia į EATEN būseną (kai Pacman suvalgo išsigandusią dvasią)."""
        self.state = GhostState.EATEN
        self.frightened_timer = 0

    # ── Piešimas ───────────────────────────────────────────────────────────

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
