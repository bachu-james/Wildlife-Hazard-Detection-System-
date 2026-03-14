from __future__ import annotations

import time
from dataclasses import dataclass, field

from .detector import Detection


@dataclass(slots=True)
class AlertGate:
    cooldown_seconds: int
    _last_sent_at: dict[str, float] = field(default_factory=dict)

    def should_send(self, detection: Detection) -> bool:
        now = time.time()
        last_sent = self._last_sent_at.get(detection.label, 0.0)
        if now - last_sent < self.cooldown_seconds:
            return False
        self._last_sent_at[detection.label] = now
        return True
