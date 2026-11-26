"""Pengujian Unit untuk Kasus Dangling-Else Kompiler."""

from src.dangling_else import run_dangling_else_investigation


def test_dangling_else_ambiguity_and_disambiguation():
    sentence = "if c1 then if c2 then other else other"
    res = run_dangling_else_investigation(sentence)

    # 1. Grammar ambigu harus menghasilkan tepat 2 parse tree
    assert res["ambiguous_grammar_result"]["parse_tree_count"] == 2
    assert res["ambiguous_grammar_result"]["is_ambiguous"] is True

    # 2. Grammar disambiguasi (Dragon Book) harus menghasilkan tepat 1 parse tree
    assert res["unambiguous_grammar_result"]["parse_tree_count"] == 1
    assert res["unambiguous_grammar_result"]["is_ambiguous"] is False

    # 3. Lark Earley mendeteksi ambiguitas eksplisit
    assert res["lark_comparison"]["earley_explicit_detected_ambiguity"] is True

    # 4. Lark LALR berhasil menyelesaikan konflik via shift-reduce
    assert res["lark_comparison"]["lalr_shift_reduce_resolution_success"] is True
