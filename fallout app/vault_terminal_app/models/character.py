from dataclasses import dataclass, field
from typing import Dict
import copy

@dataclass
class Character:
    """
    Simple character model to hold SPECIAL stats and points.
    Stats are stored as a mapping from single-letter keys ("S","P","E","C","I","A","L")
    to integer values (1..10). points_left is an integer.
    """
    stats: Dict[str, int] = field(default_factory=lambda: {s:5 for s in "SPECIAL"})
    points_left: int = 5
    default_stat_val: int = 5
    default_pool: int = 5

    def clone(self) -> "Character":
        return copy.deepcopy(self)

    def reset(self) -> None:
        self.stats = {s: self.default_stat_val for s in "SPECIAL"}
        self.points_left = self.default_pool

    def validate(self) -> bool:
        # Basic validation: all stats 1..10 and points_left >= 0
        for v in self.stats.values():
            if not (1 <= v <= 10):
                return False
        return self.points_left >= 0

    def compute_skills(self) -> Dict[str, int]:
        """
        Compute skills (percentage 0..100) from SPECIAL stat mapping.

        Implemented skills and formulas (following the provided spec / mapping):

        - Barter:        20 + (2 × CH)
        - Big Guns:      10 + (1 × AG)
        - Small Guns:    35 + (1 × AG)
        - Energy Weapons:10 + (1 × AG)
        - Explosives:    10 + (1 × PE)
        - Lockpick:      20 + (1 × ((PE + AG) / 2))
        - Medicine:      30 + (1 × ((PE + IN) / 2))
        - Melee Weapons: 20 + (1 × ((ST + AG) / 2))
        - Repair:        20 + (1 × IN)
        - Science:       25 + (2 × IN)
        - Sneak:         25 + (1 × AG)
        - Speech:        25 + (2 × CH)
        - Survival:      5  + (1 × ((IN + EN) / 2))
        - Unarmed:       15 + (1 × ((AG + ST) / 2))

        Results are rounded to integer percentages and clamped to 0..100.
        """
        # helper to read stats with defaults
        S = self.stats.get("S", self.default_stat_val)  # Strength
        P = self.stats.get("P", self.default_stat_val)  # Perception
        E = self.stats.get("E", self.default_stat_val)  # Endurance
        C = self.stats.get("C", self.default_stat_val)  # Charisma
        I = self.stats.get("I", self.default_stat_val)  # Intelligence
        A = self.stats.get("A", self.default_stat_val)  # Agility
        L = self.stats.get("L", self.default_stat_val)  # Luck (unused here)

        def clamp_int(v):
            try:
                vi = int(round(v))
            except Exception:
                vi = int(v) if isinstance(v, int) else 0
            return max(0, min(100, vi))

        skills = {
            "Barter": clamp_int(20 + (2 * C)),
            "Big Guns": clamp_int(10 + (1 * A)),
            "Energy Weapons": clamp_int(10 + (1 * A)),
            "Explosives": clamp_int(10 + (1 * P)),
            "Lockpick": clamp_int(20 + ((P + A) / 2.0)),
            "Medicine": clamp_int(30 + ((P + I) / 2.0)),
            "Melee Weapons": clamp_int(20 + ((S + A) / 2.0)),
            "Repair": clamp_int(20 + (1 * I)),
            "Science": clamp_int(25 + (2 * I)),
            "Small Guns": clamp_int(35 + (1 * A)),
            "Sneak": clamp_int(25 + (1 * A)),
            "Speech": clamp_int(25 + (2 * C)),
            "Survival": clamp_int(5 + ((I + E) / 2.0)),
            "Unarmed": clamp_int(15 + ((A + S) / 2.0)),
        }

        return skills