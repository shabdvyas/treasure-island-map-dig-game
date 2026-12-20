#!/usr/bin/env python3
"""
Treasure Island Map Dig Game
============================
A grid-based island where you follow clues and dig for buried treasure
while a rival pirate races you to the same chest.

Author: Shabd Vyas — AI Engineer (https://shabdvyas.in)
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

GRID = 10
EMPTY, PALM, ROCK, WATER = ".", "🌴", "🪨", "🌊"
DIG_MISS, DIG_HINT = "x", "?"


@dataclass
class Hunter:
    name: str
    icon: str
    pos: tuple[int, int]
    digs_left: int = 14
    clues: list[str] = field(default_factory=list)
    found: bool = False


class TreasureIsland:
    """A seeded island with one buried chest and scattered clue markers."""

    def __init__(self, seed: int = 11) -> None:
        self.rng = random.Random(seed)
        self.treasure = (self.rng.randrange(GRID), self.rng.randrange(GRID))
        self.terrain: dict[tuple[int, int], str] = {}
        self._scatter_terrain()
        self.dug: dict[tuple[int, int], str] = {}
        self.player = Hunter("You", "🧭", (0, GRID - 1))
        self.rival = Hunter("Captain Rival", "🏴‍☠️", (GRID - 1, 0))
        self.turn = 0

    def _scatter_terrain(self) -> None:
        for _ in range(14):
            cell = (self.rng.randrange(GRID), self.rng.randrange(GRID))
            if cell != self.treasure:
                self.terrain[cell] = self.rng.choice([PALM, ROCK])
        for x in range(GRID):  # shoreline
            self.terrain.setdefault((x, 0), WATER) if self.rng.random() < 0.3 else None

    # -- clues ------------------------------------------------------------
    def clue_for(self, pos: tuple[int, int]) -> str:
        tx, ty = self.treasure
        dx, dy = tx - pos[0], ty - pos[1]
        dist = abs(dx) + abs(dy)
        if dist == 0:
            return "The chest is right here!"
        ns = "north" if dy < 0 else "south" if dy > 0 else ""
        ew = "east" if dx > 0 else "west" if dx < 0 else ""
        direction = "-".join(p for p in (ns, ew) if p) or "here"
        heat = ("burning hot" if dist <= 2 else "warm" if dist <= 4
                else "cool" if dist <= 7 else "freezing cold")
        return f"{heat.capitalize()} — treasure lies {direction} ({dist} paces)."

    def distance(self, pos: tuple[int, int]) -> int:
        return abs(self.treasure[0] - pos[0]) + abs(self.treasure[1] - pos[1])

    # -- actions ----------------------------------------------------------
    def move(self, hunter: Hunter, dx: int, dy: int) -> bool:
        nx = min(GRID - 1, max(0, hunter.pos[0] + dx))
        ny = min(GRID - 1, max(0, hunter.pos[1] + dy))
        if self.terrain.get((nx, ny)) == WATER:
            return False
        hunter.pos = (nx, ny)
        return True

    def dig(self, hunter: Hunter) -> str:
        if hunter.digs_left <= 0:
            return f"{hunter.name} has no digs left!"
        hunter.digs_left -= 1
        if hunter.pos == self.treasure:
            hunter.found = True
            return f"💰 {hunter.name} dug up the TREASURE CHEST!"
        clue = self.clue_for(hunter.pos)
        hunter.clues.append(clue)
        self.dug[hunter.pos] = DIG_HINT if self.distance(hunter.pos) <= 3 else DIG_MISS
        return f"{hunter.name} digs at {hunter.pos}: empty sand. Clue: {clue}"

    # -- AI ---------------------------------------------------------------
    def ai_step(self, hunter: Hunter, smart: bool) -> str:
        """Greedy clue-following AI; the rival is slower and noisier."""
        if hunter.found or hunter.digs_left <= 0:
            return f"{hunter.name} waits."
        # Dig on the suspected spot, or periodically to gather a fresh clue.
        if self.distance(hunter.pos) == 0:
            return self.dig(hunter)
        if self.turn % 5 == 0 and self.distance(hunter.pos) > 2:
            return self.dig(hunter)
        tx, ty = self.treasure
        dx = (tx > hunter.pos[0]) - (tx < hunter.pos[0])
        dy = (ty > hunter.pos[1]) - (ty < hunter.pos[1])
        if not smart and self.rng.random() < 0.35:  # rival wanders
            dx, dy = self.rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        elif abs(tx - hunter.pos[0]) >= abs(ty - hunter.pos[1]):
            dy = 0
        else:
            dx = 0
        self.move(hunter, dx, dy)
        return f"{hunter.name} sails/walks to {hunter.pos}."

    # -- rendering --------------------------------------------------------
    def render(self) -> str:
        rows = []
        for y in range(GRID):
            cells = []
            for x in range(GRID):
                pos = (x, y)
                if pos == self.player.pos:
                    cells.append(self.player.icon)
                elif pos == self.rival.pos:
                    cells.append("R ")
                elif pos in self.dug:
                    cells.append(self.dug[pos] + " ")
                elif pos in self.terrain:
                    cells.append(self.terrain[pos])
                else:
                    cells.append(EMPTY + " ")
            rows.append(" ".join(cells))
        return "\n".join(rows)

    def play(self, max_turns: int = 40) -> None:
        print("=" * 56)
        print("TREASURE ISLAND — dig before Captain Rival does!")
        print("🧭 = you   R = rival   ? = warm dig   x = cold dig")
        print("=" * 56)
        print(self.render())
        while self.turn < max_turns:
            self.turn += 1
            print(f"\n--- Turn {self.turn} ---")
            print(self.ai_step(self.player, smart=True))
            if self.player.found:
                break
            print(self.ai_step(self.rival, smart=False))
            if self.rival.found:
                break
            if self.turn % 5 == 0:
                print(self.render())
        print("\n" + self.render())
        winner = (self.player if self.player.found else
                  self.rival if self.rival.found else None)
        if winner:
            print(f"\n🏆 {winner.name} wins in {self.turn} turns "
                  f"({winner.digs_left} digs to spare)!")
        else:
            print(f"\nNo one found the chest. It was buried at {self.treasure}.")
        print(f"Your clues collected: {len(self.player.clues)}")
        for clue in self.player.clues[-3:]:
            print("  •", clue)


def main() -> None:
    TreasureIsland(seed=11).play()


if __name__ == "__main__":
    main()
