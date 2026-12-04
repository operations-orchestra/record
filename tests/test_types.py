"""Step 1 (summarizer-text plan, Q22): the shared data shapes live in ``record``."""
from __future__ import annotations

import ast
import dataclasses
import sys
from pathlib import Path

import pytest

import record
from record import (KINDS, LINK_STATUSES, LINK_TYPES, RECORD_CLASSES, REVIEW_STATUSES, Anonymized, Entry,
                    RawRecord, RecordStore, SourceAdapter)

PKG = Path(record.__file__).parent


def _entry(**kw):
    base = dict(source="dcs", record_class="MS", kind="state", type="supply_state", element="S1",
                t_start=100, known_at=100, producer="test")
    base.update(kw)
    return Entry(**base)


def test_raw_record_fields():
    assert [f.name for f in dataclasses.fields(RawRecord)] == [
        "source", "native_id", "t_event", "t_recorded", "fields", "text", "author", "parts", "attachments"]
    r = RawRecord(source="elog", native_id="4711", t_event=1, t_recorded=2)
    with pytest.raises(dataclasses.FrozenInstanceError):
        r.text = "x"


def test_source_adapter_is_a_protocol():
    assert {"fetch", "pointer"} <= set(dir(SourceAdapter))


def test_entry_constants():
    assert RECORD_CLASSES == ("MS", "QA", "HI")
    assert KINDS == ("state", "point", "report", "feature")
    assert "proposed" in REVIEW_STATUSES
    assert LINK_TYPES == ("direct", "indirect")
    assert "confirmed" in LINK_STATUSES


def test_entry_validates():
    assert _entry().review_status == "unreviewed"
    with pytest.raises(ValueError):
        _entry(record_class="XX")
    with pytest.raises(ValueError):
        _entry(producer="")


def test_anonymized_wraps_a_raw_record():
    assert [f.name for f in dataclasses.fields(Anonymized)] == [
        "record", "author_role", "replaced", "removed", "found_by_model"]
    a = Anonymized(record=RawRecord("elog", "1", 1, 1), author_role=None, replaced=0, removed=0, found_by_model=0)
    assert a.record.native_id == "1"


def test_store_round_trip(tmp_path):
    s = RecordStore.create(tmp_path / "r.db")
    s.add_element("DET", "detector")
    s.add_element("S1", "lv_supply", parent="DET")
    eid = s.add_entry(_entry(payload={"value": "on"}))
    assert s.get_entry(eid, as_of=100).payload == {"value": "on"}
    s.close()


def test_schema_sql_ships_with_the_package():
    assert (PKG / "schema.sql").is_file()


def test_record_depends_on_the_standard_library_only():
    # record sits below every component: it may import nothing from the other repositories.
    stdlib = set(sys.stdlib_module_names) | {"record"}
    for py in PKG.glob("*.py"):
        for node in ast.walk(ast.parse(py.read_text())):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names = [node.module]
            else:
                continue
            for n in names:
                assert n.split(".")[0] in stdlib, f"{py.name} imports {n}"
