"""Informational replay against frozen, synthetic pointers."""
from lineage import trace_visibility

CLOSED = (("snap-10","snap-90"),("snap-90","snap-999"),("snap-999",None),("side-20",None))
OPEN = (("snap-10","faded-90"),("side-20",None))
HEAD = "snap-10"
CASES = (
    ("Selected lineage control", CLOSED, "snap-90", "snap-999", ("included","older")),
    ("Completely proven outside lineage", CLOSED, "side-20", "side-20", ("not_in_lineage","not_in_lineage")),
    ("Partial evidence", OPEN, "faded-90", "side-20", ("included","unknown")),
)

if __name__ == "__main__":
    for name, rows, writer, reader, expected in CASES:
        actual = trace_visibility(rows, writer=writer, head=HEAD, reader=reader)
        print(f"{name}: {actual} | expected {expected} | {'MATCH' if actual == expected else 'MISMATCH'}")
