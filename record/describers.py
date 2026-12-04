"""One line a person or a model can read for any Record entry (summarizer design, "Describer").

Each producer (an adapter, the anonymizer, the sparsifier) registers a describer for its own
``(source, type)``. An entry with no describer gets the fallback
``'<type> on <element>: <payload keys>'``, so a missing describer never blocks a summary.
"""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from .entry import Entry

ROLE = "One readable line per Record entry, registered per source and type, with a fallback."

_REGISTRY: dict[tuple[str, str], "Describer"] = {}


@runtime_checkable
class Describer(Protocol):
    def describe(self, entry: Entry) -> str:
        """One line a person or a model can read, e.g. 'PS HV-12: fault'."""
        ...


def register(source: str, type: str, describer: Describer) -> None:
    """Use ``describer`` for entries of this source and type. Registering again replaces it."""
    _REGISTRY[(source, type)] = describer


def registered() -> dict[tuple[str, str], Describer]:
    """The registry itself, keyed by ``(source, type)``."""
    return _REGISTRY


def describe(entry: Entry) -> str:
    """The registered describer's line, or ``'<type> on <element>: <payload keys>'``.

    Takes an ``Entry`` or a ``StoredEntry`` (anything with source, type, element and payload).
    Payload keys are sorted, so an entry reads the same before and after it is stored.
    With an empty payload the fallback is ``'<type> on <element>'``.
    """
    describer = _REGISTRY.get((entry.source, entry.type))
    if describer is not None:
        return describer.describe(entry)
    line = f"{entry.type} on {entry.element}"
    return f"{line}: {', '.join(sorted(entry.payload))}" if entry.payload else line
