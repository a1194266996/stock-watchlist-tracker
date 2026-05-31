from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CollectResult:
    saved: int
    failed: list[str]

    @property
    def total(self) -> int:
        return self.saved + len(self.failed)
