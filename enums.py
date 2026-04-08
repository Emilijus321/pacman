# ─────────────────────────────────────────────────────────────
#  FSM BŪSENOS IR DVASIŲ VARDAI
# ─────────────────────────────────────────────────────────────
from enum import Enum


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
