from backend.parsing import coerce_float, norm_key, parse_measure, sniff_csv


def test_parse_plain_number():
    assert parse_measure("85") == (85.0, None)


def test_parse_comma_decimal():
    assert parse_measure("85,5") == (85.5, None)


def test_parse_suffix_burta():
    assert parse_measure("100-BURTA") == (100.0, "BURTA")


def test_parse_suffix_lucrat():
    assert parse_measure("46-LUCRAT") == (46.0, "LUCRAT")


def test_parse_empty_and_none():
    assert parse_measure("") == (None, None)
    assert parse_measure(None) == (None, None)


def test_parse_non_numeric():
    assert parse_measure("abc") == (None, "abc")


def test_coerce_float():
    assert coerce_float(12) == 12.0
    assert coerce_float("12,5") == 12.5
    assert coerce_float("") is None
    assert coerce_float(None) is None


def test_norm_key_diacritics():
    assert norm_key("CHIRIȚA") == norm_key("chirita")
    assert norm_key("  Șold ") == "sold"


def test_sniff_csv_semicolon_bom():
    raw = "﻿nume;talie\nION;85\n".encode("utf-8")
    text, delimiter = sniff_csv(raw)
    assert delimiter == ";"
    assert "ION" in text


def test_sniff_csv_excel_sep_line():
    raw = "sep=;\nnume;talie\nION;85\n".encode("utf-8")
    text, delimiter = sniff_csv(raw)
    assert delimiter == ";"
    assert not text.lower().startswith("sep=")


def test_sniff_csv_comma():
    raw = "nume,talie\nION,85\n".encode("utf-8")
    _text, delimiter = sniff_csv(raw)
    assert delimiter == ","
