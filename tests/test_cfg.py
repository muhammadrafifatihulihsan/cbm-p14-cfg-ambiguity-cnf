"""Pengujian Unit untuk Representasi Formal Context-Free Grammar (CFG)."""

from src.cfg import CFG, Production


def test_cfg_creation_and_validation():
    grammar_text = """
    S -> A B | a
    A -> a | ε
    B -> b
    """
    cfg = CFG.from_string(grammar_text, start_symbol="S")
    assert cfg.start_symbol == "S"
    assert "S" in cfg.variables
    assert "A" in cfg.variables
    assert "B" in cfg.variables
    assert "a" in cfg.terminals
    assert "b" in cfg.terminals


def test_nullable_variables():
    grammar_text = """
    S -> A B
    A -> ε
    B -> C
    C -> ε
    D -> d
    """
    cfg = CFG.from_string(grammar_text, start_symbol="S")
    nullable = cfg.find_nullable()
    assert "A" in nullable
    assert "C" in nullable
    assert "B" in nullable
    assert "S" in nullable
    assert "D" not in nullable


def test_is_in_cnf_check():
    cnf_text = """
    S -> A B | a
    A -> a
    B -> b
    """
    cfg = CFG.from_string(cnf_text, start_symbol="S")
    is_cnf, violations = cfg.is_in_cnf()
    assert is_cnf is True
    assert len(violations) == 0

    non_cnf_text = """
    S -> A B C | a
    A -> a
    B -> b
    C -> c
    """
    cfg_non = CFG.from_string(non_cnf_text, start_symbol="S")
    is_cnf, violations = cfg_non.is_in_cnf()
    assert is_cnf is False
