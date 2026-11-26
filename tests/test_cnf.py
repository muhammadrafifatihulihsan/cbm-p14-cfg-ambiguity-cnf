"""Pengujian Unit untuk Transformasi 5-Tahap ke Chomsky Normal Form (CNF)."""

from src.cfg import CFG
from src.cnf_converter import CNFConverter


def test_cnf_transformation_pipeline():
    grammar_text = """
    S -> A B a | C
    A -> a | ε
    B -> b | A
    C -> c | D
    D -> d E
    E -> E
    F -> f
    """
    cfg = CFG.from_string(grammar_text, start_symbol="S")
    converter = CNFConverter(cfg)
    cnf_cfg, trace = converter.convert()

    # Pastikan hasil akhir valid CNF
    is_valid, violations = cnf_cfg.is_in_cnf()
    assert is_valid is True, f"Pelanggaran CNF: {violations}"

    # Simbol F dan D non-generating/unreachable harus tereliminasi
    assert "F" not in cnf_cfg.variables
    assert "D" not in cnf_cfg.variables
    assert "E" not in cnf_cfg.variables

    # Start symbol baru S0
    assert cnf_cfg.start_symbol.startswith("S0")


def test_epsilon_elimination():
    grammar_text = """
    S -> A B
    A -> a | ε
    B -> b
    """
    cfg = CFG.from_string(grammar_text, start_symbol="S")
    converter = CNFConverter(cfg)
    cnf_cfg, trace = converter.convert()

    is_valid, violations = cnf_cfg.is_in_cnf()
    assert is_valid is True
