import io
import os

import pytest

from backend.app import create_app


@pytest.fixture()
def client(tmp_path):
    archive = tmp_path / "archive"
    archive.mkdir()
    (archive / "VUB-TEST.gemx").write_bytes(b"PK\x03\x04 fake gemx")

    app = create_app({
        "DB_PATH": str(tmp_path / "test.sqlite"),
        "STATIC_DIR": str(tmp_path / "static"),
        "GEMX_ARCHIVE_DIR": str(archive),
        "TESTING": True,
    })
    return app.test_client()


def _make_person(client, **overrides):
    payload = {
        "nume": "ION POPESCU",
        "v_bust": 55, "v_lat_sp": 44, "v_lg_mi_sp": 74, "v_talie": 52, "v_sold": 55, "v_biceps": 42, "v_lg_maneca": 65,
        "p_pulpa": 66, "p_sold": 55, "p_talie": 44, "p_lg_pant": 105,
        "jacket_file": "VUB-TEST.gemx", "pants_file": "PUB-TEST.gemx",
    }
    payload.update(overrides)
    return client.post("/api/persons", json=payload)


def test_health(client):
    assert client.get("/api/health").get_json()["status"] == "ok"


def test_fields_metadata(client):
    data = client.get("/api/meta/fields").get_json()
    keys = [f["key"] for f in data["fields"]]
    assert "v_bust" in data["veston_features"]
    assert "p_pulpa" in data["pantaloni_features"]
    assert "v_lat_sp" in keys and "p_lg_pant" in keys


def test_create_and_get(client):
    resp = _make_person(client)
    assert resp.status_code == 201
    person = resp.get_json()
    assert person["nume"] == "ION POPESCU"
    assert person["v_bust"] == 55.0
    assert client.get(f"/api/persons/{person['id']}").status_code == 200


def test_create_requires_nume(client):
    resp = client.post("/api/persons", json={"v_bust": 55})
    assert resp.status_code == 400
    assert resp.get_json()["field"] == "nume"


def test_create_rejects_non_numeric(client):
    resp = _make_person(client, v_bust="abc")
    assert resp.status_code == 400
    assert resp.get_json()["field"] == "v_bust"


def test_duplicate_name_conflict(client):
    assert _make_person(client).status_code == 201
    assert _make_person(client).status_code == 409


def test_list_and_search(client):
    _make_person(client, nume="ION POPESCU")
    _make_person(client, nume="GHEORGHE IONESCU")
    assert len(client.get("/api/persons").get_json()["persons"]) == 2
    filtered = client.get("/api/persons?q=ionescu").get_json()["persons"]
    assert len(filtered) == 1 and filtered[0]["nume"] == "GHEORGHE IONESCU"


def test_update(client):
    pid = _make_person(client).get_json()["id"]
    resp = client.put(f"/api/persons/{pid}", json={"v_talie": 50})
    assert resp.status_code == 200
    assert resp.get_json()["v_talie"] == 50.0


def test_delete(client):
    pid = _make_person(client).get_json()["id"]
    assert client.delete(f"/api/persons/{pid}").status_code == 200
    assert client.get(f"/api/persons/{pid}").status_code == 404


def test_match_with_percent_and_priority_differences(client):
    _make_person(client, nume="A", v_bust=51, v_lat_sp=41, v_lg_mi_sp=75, v_talie=49, v_sold=54, v_biceps=41, v_lg_maneca=65,
                 jacket_file="VUB-A.gemx", pants_file="PUB-A.gemx")
    _make_person(client, nume="B", v_bust=57, v_lat_sp=45, v_lg_mi_sp=73, v_talie=54, v_sold=59, v_biceps=44, v_lg_maneca=70,
                 jacket_file="VUB-B.gemx", pants_file="PUB-B.gemx")
    data = client.post("/api/match", json={"measurements": {"v_bust": 51, "v_talie": 49}}).get_json()
    veston = data["veston"]
    assert veston["used_features"] == ["v_bust", "v_talie"]
    best = veston["results"][0]
    assert best["name"] == "A"
    assert best["file"] == "VUB-A.gemx"
    assert "match_percent" in best
    # priority feature (bust) appears first and is flagged
    assert best["differences"][0]["key"] == "v_bust"
    assert best["differences"][0]["priority"] is True


def test_match_note_when_no_measurements_for_garment(client):
    _make_person(client, nume="A", jacket_file="VUB-A.gemx", pants_file="PUB-A.gemx")
    data = client.post("/api/match", json={"measurements": {"p_pulpa": 66}}).get_json()
    assert data["veston"]["results"] == []
    assert "note" in data["veston"]


def test_csv_import(client):
    csv_text = (
        "nume;v_bust;v_talie;p_pulpa;jacket_file;pants_file\n"
        "IMPORT UNU;55;52;66;VUB-X.gemx;PUB-X.gemx\n"
        "IMPORT DOI;abc;52;66;VUB-Y.gemx;PUB-Y.gemx\n"
    )
    data = {"file": (io.BytesIO(csv_text.encode("utf-8")), "import.csv")}
    body = client.post("/api/persons/import", data=data, content_type="multipart/form-data").get_json()
    assert body["inserted"] == 1
    assert len(body["errors"]) == 1 and body["errors"][0]["row"] == 3


def test_csv_template_download(client):
    resp = client.get("/api/persons/template")
    assert resp.status_code == 200
    text = resp.get_data(as_text=True)
    assert "nume" in text and "v_bust" in text and "p_pulpa" in text


def test_file_download(client):
    pid = _make_person(client, jacket_file="VUB-TEST.gemx").get_json()["id"]
    resp = client.get(f"/api/files/veston/{pid}")
    assert resp.status_code == 200 and resp.data.startswith(b"PK")


def test_file_download_missing(client):
    pid = _make_person(client, pants_file="DOES-NOT-EXIST.gemx").get_json()["id"]
    assert client.get(f"/api/files/pantaloni/{pid}").status_code == 404


def test_upload_gemx_generates_name_and_updates(client, tmp_path):
    archive = str(tmp_path / "archive")
    pid = _make_person(client, nume="BIVOLARU ALEXANDRU").get_json()["id"]
    data = {"file": (io.BytesIO(b"PK\x03\x04 new pattern"), "oarecare.gemx")}
    resp = client.post(f"/api/files/upload/veston/{pid}", data=data, content_type="multipart/form-data")
    assert resp.status_code == 201
    body = resp.get_json()
    assert body["filename"] == "VUB-BIVOLARUA.gemx"
    assert body["person"]["jacket_file"] == "VUB-BIVOLARUA.gemx"
    assert os.path.isfile(os.path.join(archive, "VUB-BIVOLARUA.gemx"))


def test_upload_gemx_does_not_overwrite(client, tmp_path):
    archive = tmp_path / "archive"
    (archive / "VUB-BIVOLARUA.gemx").write_bytes(b"PK\x03\x04 old")
    pid = _make_person(client, nume="BIVOLARU ALEXANDRU").get_json()["id"]
    data = {"file": (io.BytesIO(b"PK\x03\x04 newer"), "x.gemx")}
    body = client.post(f"/api/files/upload/veston/{pid}", data=data, content_type="multipart/form-data").get_json()
    assert body["filename"] == "VUB-BIVOLARUA-2.gemx"
    assert (archive / "VUB-BIVOLARUA.gemx").read_bytes() == b"PK\x03\x04 old"


def test_upload_rejects_non_gemx(client):
    pid = _make_person(client).get_json()["id"]
    data = {"file": (io.BytesIO(b"hello"), "notes.txt")}
    resp = client.post(f"/api/files/upload/veston/{pid}", data=data, content_type="multipart/form-data")
    assert resp.status_code == 400
