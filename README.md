# record

The shared data shapes of the Operations Orchestra, and the Record store. Every component imports
these from here, and `record` imports nothing but the Python standard library.

| Module | Holds |
|---|---|
| `raw.py` | `RawRecord` (one record as a source gives it) and the `SourceAdapter` contract |
| `anonymized.py` | `Anonymized`, the anonymizer's output |
| `entry.py` | `Entry`, the common envelope of a Record entry, and its constants (classes, kinds, review and link statuses) |
| `describers.py` | the `Describer` registry: one readable line per entry, with a fallback |
| `store.py`, `schema.sql`, `schema_doc.py` | `RecordStore`, the only code that holds SQL, its schema and the schema's meaning for people |

The other repositories find this one through `PYTHONPATH` (`../record`, set by `example-device/pixi.toml`).
Tests: `pixi run test-summarizer` from `example-device/`, or `pytest ../record/tests` there.
