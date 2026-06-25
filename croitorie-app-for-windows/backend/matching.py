"""Nearest-neighbour matching engine.

Two independent searches per query (jacket / pants), each on its own feature set
(derived from the Gemini CAD measurement tables), using *weighted* standardized
(z-score) Euclidean distance. Priority measurements get a higher weight so they
dominate the match, and are flagged + listed first in the per-measurement
breakdown so they are shown relevantly.

Only the measurements the user actually filled in are used. Pure Python.
"""
import math

from backend.fields import FIELDS

# Feature order is priority-first so the difference breakdown reads top-down by
# importance. Veston: bust then back width; pantaloni: thigh and seat.
VESTON_FEATURES = ["v_bust", "v_lat_sp", "v_lg_mi_sp", "v_talie", "v_sold", "v_biceps", "v_lg_maneca"]
PANTS_FEATURES = ["p_pulpa", "p_sold", "p_talie", "p_lg_pant"]

# Higher weight => the feature matters more in the distance. Default is 1.0.
WEIGHTS = {
    "v_bust": 3.0,
    "v_lat_sp": 2.0,
    "p_pulpa": 3.0,
    "p_sold": 3.0,
}
PRIORITY = {"v_bust", "v_lat_sp", "p_pulpa", "p_sold"}

_LABELS = {f["key"]: f["label"] for f in FIELDS}
_EPS = 1e-9


def _weight(feature):
    return WEIGHTS.get(feature, 1.0)


def _stats(rows, features):
    """Per-feature mean and std over the reference rows, ignoring missing values."""
    means, stds = {}, {}
    for f in features:
        values = [r[f] for r in rows if r.get(f) is not None]
        if values:
            mean = sum(values) / len(values)
            variance = sum((v - mean) ** 2 for v in values) / len(values)
            std = math.sqrt(variance)
        else:
            mean, std = 0.0, 0.0
        means[f] = mean
        stds[f] = std if std > _EPS else 1.0
    return means, stds


def closeness_label(avg_z):
    if avg_z < 0.6:
        return "Foarte apropiat"
    if avg_z < 1.2:
        return "Apropiat"
    if avg_z < 2.0:
        return "Acceptabil"
    return "Îndepărtat"


def match_percent(avg_z):
    """Relative closeness as a percentage; 100% for an identical match."""
    return round(100.0 / (1.0 + avg_z))


def match(reference_rows, query, features, file_key, top_n=4):
    """Return {"used_features", "results"} for one garment.

    Distance is weighted standardized Euclidean over the populated query
    features. Each result carries a per-measurement cm breakdown (priority first,
    with a ``priority`` flag) plus match_percent and closeness.
    """
    used = [f for f in features if query.get(f) is not None]
    rows = [r for r in reference_rows if r.get(file_key)]
    if not rows or not used:
        return {"used_features": used, "results": []}

    means, stds = _stats(rows, used)
    weight_sum = sum(_weight(f) for f in used)

    scored = []
    for row in rows:
        total = 0.0
        for f in used:
            qz = (query[f] - means[f]) / stds[f]
            ref_val = row.get(f)
            if ref_val is None:
                ref_val = means[f]
            rz = (ref_val - means[f]) / stds[f]
            total += _weight(f) * (qz - rz) ** 2
        scored.append((math.sqrt(total), row))
    scored.sort(key=lambda pair: pair[0])

    results = []
    for distance, row in scored[:top_n]:
        # Normalise by total weight so the percentage stays comparable.
        avg_z = distance / math.sqrt(weight_sum) if weight_sum else distance
        differences = []
        for f in used:
            client = query[f]
            reference = row.get(f)
            delta = round(client - reference, 1) if reference is not None else None
            differences.append({
                "key": f,
                "label": _LABELS.get(f, f),
                "client": client,
                "reference": reference,
                "delta": delta,
                "priority": f in PRIORITY,
            })
        results.append({
            "person_id": row.get("id"),
            "name": row.get("nume"),
            "file": row.get(file_key),
            "distance": round(distance, 3),
            "match_percent": match_percent(avg_z),
            "closeness": closeness_label(avg_z),
            "differences": differences,
        })
    return {"used_features": used, "results": results}
