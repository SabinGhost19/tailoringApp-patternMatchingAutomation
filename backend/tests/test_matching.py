from backend.matching import PANTS_FEATURES, VESTON_FEATURES, match

# Real CSV-derived reference data (subset of people).
REFERENCE = [
    {"id": 1, "nume": "BIVOLARU ALEXANDRU", "jacket_file": "VUB-BIVOLARUA.gemx", "pants_file": "PUB-BIVOLARUA.gemx",
     "v_bust": 51.04, "v_lat_sp": 41.1, "v_lg_mi_sp": 75.17, "v_talie": 49.52, "v_sold": 54.05, "v_biceps": 40.88, "v_lg_maneca": 65.18,
     "p_pulpa": 64.86, "p_sold": 54.04, "p_talie": 45.52, "p_lg_pant": 104.05},
    {"id": 2, "nume": "BUCURA SILVIU", "jacket_file": "VUB-BUCURA.gemx", "pants_file": "PUB-BUCURA.gemx",
     "v_bust": 57.69, "v_lat_sp": 45.1, "v_lg_mi_sp": 73.56, "v_talie": 54.35, "v_sold": 58.96, "v_biceps": 43.99, "v_lg_maneca": 70.07,
     "p_pulpa": 74.68, "p_sold": 60.09, "p_talie": 49.18, "p_lg_pant": 98.47},
    {"id": 3, "nume": "BOC VLAD", "jacket_file": "VUB-BOC.gemx", "pants_file": "PUB-BOC.gemx",
     "v_bust": 50.83, "v_lat_sp": 39.45, "v_lg_mi_sp": 74.97, "v_talie": 47.72, "v_sold": 53.29, "v_biceps": 40.6, "v_lg_maneca": 71.08,
     "p_pulpa": 64.93, "p_sold": 53.41, "p_talie": 43.08, "p_lg_pant": 112.03},
]


def test_veston_exact_match_first():
    biv = REFERENCE[0]
    query = {f: biv[f] for f in VESTON_FEATURES}
    out = match(REFERENCE, query, VESTON_FEATURES, "jacket_file")
    best = out["results"][0]
    assert best["name"] == "BIVOLARU ALEXANDRU"
    assert best["file"] == "VUB-BIVOLARUA.gemx"
    assert best["match_percent"] == 100


def test_pants_exact_match_first():
    biv = REFERENCE[0]
    query = {f: biv[f] for f in PANTS_FEATURES}
    out = match(REFERENCE, query, PANTS_FEATURES, "pants_file")
    assert out["results"][0]["name"] == "BIVOLARU ALEXANDRU"


def test_only_populated_fields_used():
    query = {"v_bust": 51.0, "v_talie": 49.0}
    out = match(REFERENCE, query, VESTON_FEATURES, "jacket_file")
    assert out["used_features"] == ["v_bust", "v_talie"]
    assert {d["key"] for d in out["results"][0]["differences"]} == {"v_bust", "v_talie"}


def test_differences_priority_first_and_flagged():
    query = {f: REFERENCE[0][f] for f in VESTON_FEATURES}
    out = match(REFERENCE, query, VESTON_FEATURES, "jacket_file")
    diffs = out["results"][0]["differences"]
    # priority features (bust, back width) come first and are flagged
    assert diffs[0]["key"] == "v_bust" and diffs[0]["priority"] is True
    assert diffs[1]["key"] == "v_lat_sp" and diffs[1]["priority"] is True
    assert diffs[2]["priority"] is False


def test_priority_feature_is_weighted_more():
    # bust and back width share the same distribution, so a raw 10-unit deviation
    # gives the same z; the higher weight on bust must make B (bust off) rank
    # below C (back width off).
    fixed = {"v_lg_mi_sp": 70, "v_talie": 50, "v_sold": 50, "v_biceps": 40, "v_lg_maneca": 65}
    refs = [
        {"id": 1, "nume": "A", "jacket_file": "A.gemx", "v_bust": 50, "v_lat_sp": 50, **fixed},
        {"id": 2, "nume": "B", "jacket_file": "B.gemx", "v_bust": 60, "v_lat_sp": 50, **fixed},
        {"id": 3, "nume": "C", "jacket_file": "C.gemx", "v_bust": 50, "v_lat_sp": 60, **fixed},
    ]
    query = {"v_bust": 50, "v_lat_sp": 50, **fixed}
    names = [r["name"] for r in match(refs, query, VESTON_FEATURES, "jacket_file")["results"]]
    assert names == ["A", "C", "B"]


def test_empty_query_and_reference():
    assert match(REFERENCE, {}, VESTON_FEATURES, "jacket_file")["results"] == []
    assert match([], {"v_bust": 50}, VESTON_FEATURES, "jacket_file")["results"] == []


def test_rows_without_file_excluded():
    refs = [{"id": 1, "nume": "NoFile", "jacket_file": None, "v_bust": 51}]
    assert match(refs, {"v_bust": 51}, VESTON_FEATURES, "jacket_file")["results"] == []
