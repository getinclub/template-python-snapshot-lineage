# The Snapshot That Looked Missing

A fictional snapshot preview draws conclusions from retained rows and labels a reader as older without checking the selected history. An independently evidenced commit may belong to the selected history even when its own metadata row isn't retained. Repair the preview without modifying its evidence.

Edit only `trace_visibility` in `lineage.py`. Keep the input validator, monitor and unit tests. Use Python 3.11+ standard library only.

```sh
python monitor.py
python -m unittest discover -v
```

The monitor is informational; unittest is the local acceptance gate. Open a PR against main with the before/after and regression evidence.

## Exact API

`trace_visibility(rows, *, writer, head, reader) -> tuple[str, str]`

- `rows` is an exact built-in tuple of exact built-in pairs `(snapshot, parent)`. Snapshot IDs are unique nonempty exact built-in strings. A parent is an exact nonempty string, or `None` marking a known root. A non-null parent need not have a retained row.
- The keyword-only `writer`, `head` and `reader` are exact nonempty strings or `None` for unavailable pointers. IDs are opaque, case-sensitive, compared literally. The writer pointer is independently evidenced as a committed snapshot; this function does not establish commitment itself.
- Validate all input before classification, including rows outside the selected lineage. Invalid types, duplicate snapshot IDs and any cycle in retained rows (including a self-loop) raise `ValueError`. Missing parent rows aren't cycles and are allowed. Keep the supplied `validate` call.
- Follow only the selected head's path through parent pointers. A known head proves its own identity, and a known parent pointer proves its parent's identity **even if no row for that identity is retained**. Check for the target when visiting each ID, before deciding whether the next link is available.
- Return `(writer_status, reader_status)` as an exact tuple of exact strings. A writer visited on that path is `"included"`. A reader equal to the head is `"at_head"`; a reader visited as a strict ancestor is `"older"`.
- For a supplied target not visited, report `"not_in_lineage"` only if the path reaches an explicit `None` parent. If a row is missing before the ancestry is closed, report `"unknown"` for unproven targets. A missing head or missing target pointer always yields `"unknown"` for the relevant comparison.
- No clock, timestamp ordering, numeric ID ordering, or inference from membership in the entire table. Do not follow edges from children to decide visibility from a head. Use iterative traversal with O(N) expected time/space for N rows, ignoring string hashing/comparison costs. No mutation or cross-call state.

These are frozen synthetic single-parent facts. No live storage, snapshots, jobs, commits, configuration changes, retries or hosted tools are used. Inclusion in this model is not an operational guarantee of data visibility or system correctness.
