"""Step 1 (summarizer-text plan): the Describer registry and its fallback (summarizer design)."""
from __future__ import annotations

import pytest

from record import Describer, Entry, describe, register
from record.describers import registered


def _entry(**kw):
    base = dict(source="dcs", record_class="MS", kind="state", type="hv_state", element="HV-12",
                t_start=100, known_at=100, producer="test", payload={"value": "fault", "channel": 3})
    base.update(kw)
    return Entry(**base)


@pytest.fixture(autouse=True)
def _clean_registry():
    saved = registered()
    yield
    registered().clear()
    registered().update(saved)


class _Hv:
    def describe(self, entry: Entry) -> str:
        return f"PS {entry.element}: {entry.payload['value']}"


def test_fallback_names_type_element_and_payload_keys():
    assert describe(_entry()) == "hv_state on HV-12: channel, value"


def test_fallback_without_payload():
    assert describe(_entry(payload={})) == "hv_state on HV-12"


def test_registered_describer_is_used_for_its_source_and_type():
    register("dcs", "hv_state", _Hv())
    assert describe(_entry()) == "PS HV-12: fault"
    # another type of the same source still falls back
    assert describe(_entry(type="lv_state")) == "lv_state on HV-12: channel, value"


def test_registering_again_replaces():
    register("dcs", "hv_state", _Hv())

    class _Other:
        def describe(self, entry):
            return "other"

    register("dcs", "hv_state", _Other())
    assert describe(_entry()) == "other"


def test_describer_is_a_protocol():
    assert isinstance(_Hv(), Describer)


def test_a_stored_entry_is_described_too(tmp_path):
    from record import RecordStore
    s = RecordStore.create(tmp_path / "r.db")
    s.add_element("HV-12", "lv_supply")
    eid = s.add_entry(_entry())
    assert describe(s.get_entry(eid, as_of=100)) == "hv_state on HV-12: channel, value"
    s.close()
