"""Validate the complete frozen parent-pointer table."""
def required_id(value):
    return type(value) is str and bool(value)


def optional_id(value):
    return value is None or required_id(value)


def validate(rows, writer, head, reader):
    if type(rows) is not tuple or not all(map(optional_id, (writer, head, reader))):
        raise ValueError("invalid rows or pointer ID")
    parents = {}
    for row in rows:
        if type(row) is not tuple or len(row) != 2:
            raise ValueError("expected exact parent row pair")
        snapshot, parent = row
        if not required_id(snapshot) or not optional_id(parent):
            raise ValueError("invalid snapshot or parent ID")
        if snapshot in parents:
            raise ValueError("duplicate snapshot row")
        parents[snapshot] = parent
    finished = set()
    for snapshot in parents:
        cursor = snapshot
        path = set()
        while cursor in parents and cursor not in finished:
            if cursor in path:
                raise ValueError("cycle in retained rows")
            path.add(cursor)
            cursor = parents[cursor]
        finished.update(path)
    return parents
