"""The anonymizer's output: a raw record with every personal identifier replaced or removed."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .raw import RawRecord

ROLE = "A raw record after the anonymizer: names replaced by roles or removed, with counters."


@dataclass(frozen=True)
class Anonymized:
    """A raw record with every personal identifier replaced or removed.

    In ``text`` and in every string value of ``fields``, a person on shift becomes ``[<role>]``
    (several roles joined with ``/``, e.g. ``[DQM shifter/DCS shifter]``), anyone else becomes
    ``[person]``, any e-mail address becomes ``[email]``, and any phone number becomes ``[phone]``.
    The counters count those tokens.
    """

    record: RawRecord                  # author set to None; text and fields rewritten
    author_role: Optional[str]         # the author's roles at t_recorded, joined with "/"; None if not on shift
    replaced: int                      # role tokens written, [<role>]
    removed: int                       # [person], [email] and [phone] tokens written
    found_by_model: int                # of all tokens, those only Pass 2 found; 0 until Pass 2 exists
