# ─────────────────────────────────────────────────────────────
#  PALEIDIMO TAŠKAS  –  čia prasideda žaidimas
# ─────────────────────────────────────────────────────────────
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

from game import Game

if __name__ == "__main__":
    game = Game()
    game.run()
