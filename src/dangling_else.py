"""Modul Studi Kasus Khusus: Permasalahan Dangling-Else pada Kompiler.

Menginvestigasi:
1. Grammar Ambigu klasik kondisional if-then-else.
2. Grammar Disambiguasi (Dragon Book Matched/Open Stmt Refactoring).
3. Resolusi Shift-Reduce pada Parser LALR(1) / Lark.
4. Mekanisme Kompiler Modern CPython berbasis Grammar PEG (python.gram).
"""

from typing import Dict, Any, List
from src.cfg import CFG
from src.ambiguity import analyze_grammar_ambiguity
import lark


AMBIGUOUS_GRAMMAR_TEXT = """
stmt -> if expr then stmt | if expr then stmt else stmt | other
expr -> c1 | c2 | c3
"""

DISAMBIGUATED_GRAMMAR_TEXT = """
stmt -> matched_stmt | open_stmt
matched_stmt -> if expr then matched_stmt else matched_stmt | other
open_stmt -> if expr then stmt | if expr then matched_stmt else open_stmt
expr -> c1 | c2 | c3
"""


def run_dangling_else_investigation(test_sentence: str = "if c1 then if c2 then other else other") -> Dict[str, Any]:
    """Menjalankan eksperimen komparatif komprehensif pada kasus Dangling-Else."""
    # 1. Grammar Ambigu
    cfg_ambig = CFG.from_string(AMBIGUOUS_GRAMMAR_TEXT, start_symbol="stmt")
    ambig_result = analyze_grammar_ambiguity(cfg_ambig, test_sentence)

    # 2. Grammar Disambiguasi
    cfg_unambig = CFG.from_string(DISAMBIGUATED_GRAMMAR_TEXT, start_symbol="stmt")
    unambig_result = analyze_grammar_ambiguity(cfg_unambig, test_sentence)

    # 3. Analisis Lark (LALR Shift-Reduce vs Earley Explicit)
    lark_lalr_grammar = """
    ?start: stmt
    stmt: "if" expr "then" stmt
        | "if" expr "then" stmt "else" stmt
        | "other"
    expr: "c1" | "c2" | "c3"
    %import common.WS
    %ignore WS
    """
    
    # Lark Earley dengan ambiguity='explicit'
    earley_lark = lark.Lark(lark_lalr_grammar, parser="earley", ambiguity="explicit")
    earley_tree = earley_lark.parse(test_sentence)
    earley_has_ambig = "_ambig" in str(earley_tree)

    # Lark LALR (Shift-Reduce)
    lalr_success = False
    lalr_tree_str = ""
    try:
        lalr_lark = lark.Lark(lark_lalr_grammar, parser="lalr")
        lalr_tree = lalr_lark.parse(test_sentence)
        lalr_success = True
        lalr_tree_str = lalr_tree.pretty()
    except Exception as e:
        lalr_tree_str = f"LALR Conflict/Error: {e}"

    # 4. Ringkasan Analisis Kompiler CPython PEG
    cpython_peg_analysis = {
        "parser_type": "PEG (Parsing Expression Grammar) via pegen",
        "dangling_else_strategy": "Sintaksis Indentasi Blok (INDENT / DEDENT) & Ordered Choice (/)",
        "grammar_rule": "if_stmt: 'if' named_expression ':' block elif_stmt | 'if' named_expression ':' block [else_block]",
        "penjelasan": (
            "CPython sejak versi 3.9 meninggalkan LL(1) pgen dan mengadopsi PEG parser. "
            "Pada Python, ambiguitas dangling-else dieliminasi sepenuhnya pada fase leksikal melalui "
            "token INDENT dan DEDENT, sehingga klausa 'else:' secara pasti terikat pada tingkat indentasi "
            "blok 'if' yang sejajar tanpa kemungkinan interpretasi alternatif."
        )
    }

    return {
        "input_sentence": test_sentence,
        "ambiguous_grammar_result": ambig_result,
        "unambiguous_grammar_result": unambig_result,
        "lark_comparison": {
            "earley_explicit_detected_ambiguity": earley_has_ambig,
            "earley_tree_repr": str(earley_tree),
            "lalr_shift_reduce_resolution_success": lalr_success,
            "lalr_tree_pretty": lalr_tree_str,
            "shift_reduce_explanation": (
                "Parser LALR(1) menyelesaikan konflik shift-reduce dengan memprioritaskan SHIFT "
                "daripada REDUCE saat membaca token 'else'. Tindakan shift menyebabkan token 'else' "
                "dikonsumsi oleh klausa 'if' terdalam (nearest if), sesuai dengan semantik bahasa C/Java."
            )
        },
        "cpython_peg_analysis": cpython_peg_analysis
    }
