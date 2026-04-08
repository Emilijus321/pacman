# ─────────────────────────────────────────────────────────────
#  PACMAN KLASĖ  –  valdymas ir piešimas
# ─────────────────────────────────────────────────────────────
import math
import pygame

from constants import CELL_SIZE, COLS, ROWS, YELLOW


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
