"""Pengujian Unit untuk Analisis Ambiguitas dan Parse Tree."""

from src.cfg import CFG
from src.ambiguity import EarleyAmbiguityParser, analyze_grammar_ambiguity


def test_arithmetic_ambiguity_detection():
    # E -> E + E | id adalah grammar klasik yang ambigu
    grammar_text = """
    E -> E + E | id
    """
    cfg = CFG.from_string(grammar_text, start_symbol="E")
    res = analyze_grammar_ambiguity(cfg, "id + id + id")
    assert res["is_ambiguous"] is True
    assert res["parse_tree_count"] >= 2


def test_arithmetic_unambiguous():
    # Grammar bertingkat dengan presedensi tidak ambigu
    grammar_text = """
    E -> E + T | T
    T -> id
    """
    cfg = CFG.from_string(grammar_text, start_symbol="E")
    res = analyze_grammar_ambiguity(cfg, "id + id + id")
    assert res["is_ambiguous"] is False
    assert res["parse_tree_count"] == 1
