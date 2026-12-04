"""What every source adapter hands over: one record as the source gives it, and the adapter contract.

An adapter is the only code that talks to an existing system. It reads, never writes, and
hands the rest of the feed records in one shape (``RawRecord``). Turning a raw record into
Record entries happens after anonymization, so an adapter never decides what the Record says.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterator, Optional, Protocol

ROLE = "The one shape every source adapter hands over, and the contract every adapter keeps."


@dataclass(frozen=True)
class RawRecord:
    """One record as the source gives it. May contain personal names: never stored as is."""

    source: str                          # e.g. "elog", "certification", "downtime", "runcontrol", "slides"
    native_id: str                       # the source's own identifier; becomes the pointer
    t_event: int                         # when it happened
    t_recorded: int                      # when the source recorded it (becomes known_at)
    fields: dict[str, Any] = field(default_factory=dict)
    text: str = ""                       # free text, if any
    author: Optional[str] = None         # a person; removed by the anonymizer
    parts: list[str] = field(default_factory=list)       # detector parts the source names explicitly
    attachments: list[str] = field(default_factory=list)  # e.g. plots attached to a logbook entry


class SourceAdapter(Protocol):
    """The contract. One implementation per existing system."""

    source: str

    def fetch(self, t0: int, t1: int, as_of: int) -> Iterator[RawRecord]:
        """Records whose event time overlaps [t0, t1] and that the source held by ``as_of``."""
        raise NotImplementedError

    def pointer(self, record: RawRecord) -> str:
        """A stable reference back into the source, stored on the entry instead of a copy."""
        raise NotImplementedError
