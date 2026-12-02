"""Review two pointers against a selected snapshot head."""
from contract import validate


def trace_visibility(rows, *, writer, head, reader):
    parents = validate(rows, writer, head, reader)
    writer_status = "unknown"
    reader_status = "unknown"
    if head is not None and writer is not None:
        writer_status = "included" if writer == head or writer in parents else "not_in_lineage"
    if head is not None and reader is not None:
        reader_status = "at_head" if reader == head else "older"
    return writer_status, reader_status
