"""Four-way, one-green-at-a-time educational signal controller."""

from dataclasses import dataclass, field
import math

DIRECTIONS = ("North", "South", "East", "West")
WEIGHTS = {"bicycle": 0.5, "motorcycle": 0.5, "car": 1.0,
           "bus": 3.0, "truck": 3.0, "auto-rickshaw": 1.0}


def demand(counts, weights=WEIGHTS):
    return sum(counts.get(name, 0) * weight for name, weight in weights.items())


def density(score, moderate=10, heavy=25):
    return "Heavy" if score >= heavy else "Moderate" if score >= moderate else "Low"


@dataclass
class Settings:
    minimum: int = 10
    maximum: int = 60
    yellow: int = 3
    clearance: int = 2
    wait_target: int = 120


@dataclass
class Controller:
    scores: dict
    settings: Settings = field(default_factory=Settings)
    phase: str = "idle"
    active: str | None = None
    previous: str | None = None
    next_direction: str | None = None
    remaining: float = 0
    elapsed: float = 0
    last_served: dict = field(default_factory=dict)
    green_duration: int = 0

    def __post_init__(self):
        self.last_served = {road: 0.0 for road in DIRECTIONS}

    def waiting(self, road):
        if self.phase == "green" and road == self.active:
            return 0
        return max(0, self.elapsed - self.last_served[road])

    def choose(self, exclude=None):
        candidates = [r for r in DIRECTIONS if self.scores.get(r, 0) > 0 and r != exclude]
        if not candidates:
            return None
        overdue = [r for r in candidates if self.waiting(r) >= self.settings.wait_target]
        if overdue:
            return max(overdue, key=lambda r: (self.waiting(r), self.scores[r]))
        return max(candidates, key=lambda r: (self.scores[r], self.waiting(r)))

    def start(self):
        if self.phase != "idle":
            return
        road = self.choose()
        if road:
            self._green(road)

    def _green(self, road):
        self.phase = "green"
        self.active = road
        self.next_direction = self.choose(exclude=road) or road
        self.green_duration = round(min(self.settings.maximum,
                                        max(self.settings.minimum, self.scores[road] * 1.5)))
        self.remaining = float(self.green_duration)
        self.last_served[road] = self.elapsed

    def _advance(self):
        if self.phase == "green":
            self.previous = self.active
            self.last_served[self.active] = self.elapsed
            self.phase = "yellow"
            self.remaining = float(self.settings.yellow)
            self.next_direction = self.choose(exclude=self.active) or self.choose()
        elif self.phase == "yellow":
            self.phase = "all-red"
            self.active = None
            self.remaining = float(self.settings.clearance)
        elif self.phase == "all-red":
            road = self.choose(exclude=self.previous) or self.choose()
            if road:
                self._green(road)
            else:
                self.phase = "idle"
                self.remaining = 0
                self.next_direction = None

    def tick(self, seconds):
        """Advance simulation time; never skip a mandatory transition."""
        if seconds < 0:
            raise ValueError("Elapsed time cannot be negative")
        while seconds > 0 and self.phase != "idle":
            step = min(seconds, self.remaining)
            self.elapsed += step
            self.remaining -= step
            seconds -= step
            if self.remaining <= 1e-9:
                self._advance()
        if self.phase == "green":
            self.next_direction = self.choose(exclude=self.active) or self.active

    def next_phase(self):
        """Manual step preserves the full duration of each phase."""
        if self.phase != "idle":
            self.tick(self.remaining)

    def lights(self):
        return {road: (self.phase if road == self.active and self.phase in ("green", "yellow")
                       else "red") for road in DIRECTIONS}

    def countdown(self):
        return math.ceil(self.remaining)
