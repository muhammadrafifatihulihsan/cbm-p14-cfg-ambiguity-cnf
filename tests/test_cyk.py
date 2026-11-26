"""Pengujian Unit untuk Algoritma Cocke-Younger-Kasami (CYK)."""

from src.cfg import CFG
from src.cyk_parser import CYKParser


def test_cyk_parser_acceptance():
    # Grammar CNF sederhana
    # S -> A B | B C
    # A -> B A | a
    # B -> C C | b
    # C -> A B | a
    grammar_text = """
    S -> A B | B C
    A -> B A | a
    B -> C C | b
    C -> A B | a
    """
    cfg = CFG.from_string(grammar_text, start_symbol="S")
    parser = CYKParser(cfg)

    # Valid string: b a a b a
    res1 = parser.parse(["b", "a", "a", "b", "a"])
    assert res1["accepted"] is True
    assert len(res1["triangular_matrix"]) == 5

    # Invalid string: a
    res2 = parser.parse(["a"])
    assert res2["accepted"] is False
