"""Exact, per-group changes between two confirmed images of the same day."""

from copy import deepcopy

from schedule_image import timeline_segments


def day_snapshot(data, offset):
    """Store only the time axis and intervals; polling/highlight changes are not edits."""
    day = data["days"][offset]
    rows = {}
    for row in day["rows"]:
        if row["id"] in rows:
            raise ValueError("Duplicate schedule group")
        parts = []
        for part in timeline_segments(day, row):
            if parts and parts[-1]["kind"] == part["kind"]:
                parts[-1]["end"] = part["end"]
            else:
                parts.append({k: part[k] for k in ("start", "end", "kind")})
        rows[row["id"]] = parts
    return {"date": day["date"], "axis": deepcopy(day["slots"]),
            "time_zone": data.get("time_zone"), "rows": rows}


def changes_between(previous, current):
    """Only clear↔outage is conclusive; absent/forecast/unknown is never cancellation."""
    if not previous or any(previous.get(k) != current.get(k) for k in ("date", "axis", "time_zone")):
        return {}
    result = {}
    for group, new in current["rows"].items():
        old = previous.get("rows", {}).get(group, [])
        i = j = 0
        changes = []
        while i < len(old) and j < len(new):
            before, after = old[i], new[j]
            start, end = max(before["start"], after["start"]), min(before["end"], after["end"])
            kind = {("clear", "outage"): "added", ("outage", "clear"): "removed"}.get(
                (before["kind"], after["kind"]))
            if start < end and kind:
                if changes and changes[-1]["end"] == start and changes[-1]["kind"] == kind:
                    changes[-1]["end"] = end
                else:
                    changes.append(dict(start=start, end=end, kind=kind))
            if before["end"] <= after["end"]:
                i += 1
            if after["end"] <= before["end"]:
                j += 1
        if changes:
            result[group] = changes
    return result


def image_comparison(record, snapshot, binding):
    """Retain a revision's baseline during clock-only edits and after restarting."""
    if not record or record["binding"] != binding:
        baseline = None
    elif record.get("snapshot") == snapshot:
        baseline = record.get("baseline")
    else:
        baseline = record.get("snapshot")
    return changes_between(baseline, snapshot), baseline
