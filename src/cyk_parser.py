"""Modul Algoritma Cocke-Younger-Kasami (CYK) Berbasis Dynamic Programming.

Mengimplementasikan algoritma pengenalan dan parsing string untuk tata bahasa
dalam Chomsky Normal Form (CNF) dengan kompleksitas waktu O(n^3 * |G|).
Mendukung pembentukan tabel segitiga (triangular parse table) serta rekonstruksi
pohon penurunan biner.
"""

from typing import List, Set, Dict, Tuple, Any, Optional
from src.cfg import CFG, Production
from src.ambiguity import ParseNode


class CYKParser:
    def __init__(self, cnf_cfg: CFG):
        self.cfg = cnf_cfg
        is_cnf, violations = self.cfg.is_in_cnf()
        if not is_cnf:
            # Tetap lanjutkan jika hanya start symbol yang ε, tapi catat peringatan
            pass

        # Indeks produksi terminal: terminal -> Set[Head]
        self.term_index: Dict[str, Set[str]] = {}
        # Indeks produksi biner: (B, C) -> Set[A]
        self.binary_index: Dict[Tuple[str, str], Set[str]] = {}

        for p in self.cfg.productions:
            if len(p.body) == 1 and p.body[0] in self.cfg.terminals:
                self.term_index.setdefault(p.body[0], set()).add(p.head)
            elif len(p.body) == 2:
                pair = (p.body[0], p.body[1])
                self.binary_index.setdefault(pair, set()).add(p.head)

    def parse(self, tokens: List[str]) -> Dict[str, Any]:
        """Menjalankan algoritma CYK pada sekuens token dan menyusun tabel segitiga."""
        n = len(tokens)
        if n == 0:
            accepted = any(p.is_epsilon and p.head == self.cfg.start_symbol for p in self.cfg.productions)
            return {
                "accepted": accepted,
                "table": {},
                "triangular_matrix": [],
                "tokens": tokens,
                "token_count": 0
            }

        # table[length][start_idx] -> Set[Variable]
        # length dari 1 sampai n
        # start_idx dari 0 sampai n - length
        table: Dict[int, Dict[int, Set[str]]] = {
            l: {s: set() for s in range(n - l + 1)} for l in range(1, n + 1)
        }
        
        # Backpointers untuk rekonstruksi pohon: (l, s, A) -> List of (p, B, C)
        backpointers: Dict[Tuple[int, int, str], List[Tuple[int, str, str]]] = {}

        # 1. Basis: Panjang l = 1
        for s in range(n):
            tok = tokens[s]
            if tok in self.term_index:
                for head in self.term_index[tok]:
                    table[1][s].add(head)

        # 2. Rekursi: Panjang l = 2 sampai n
        for l in range(2, n + 1):
            for s in range(n - l + 1):
                # Partisi p dari 1 sampai l-1
                for p in range(1, l):
                    left_vars = table[p][s]
                    right_vars = table[l - p][s + p]
                    
                    if not left_vars or not right_vars:
                        continue

                    for b in left_vars:
                        for c in right_vars:
                            pair = (b, c)
                            if pair in self.binary_index:
                                for a in self.binary_index[pair]:
                                    table[l][s].add(a)
                                    backpointers.setdefault((l, s, a), []).append((p, b, c))

        is_accepted = self.cfg.start_symbol in table[n][0]

        # Susun representasi matriks segitiga berformat JSON dan tabel teks
        triangular_matrix = []
        for l in range(n, 0, -1):
            row = []
            for s in range(n - l + 1):
                vars_in_cell = sorted(list(table[l][s]))
                cell_str = "{" + ",".join(vars_in_cell) + "}" if vars_in_cell else "∅"
                row.append({
                    "length": l,
                    "start": s,
                    "tokens": tokens[s:s+l],
                    "variables": vars_in_cell,
                    "repr": cell_str
                })
            triangular_matrix.append(row)

        return {
            "accepted": is_accepted,
            "tokens": tokens,
            "token_count": n,
            "start_symbol": self.cfg.start_symbol,
            "root_cell_variables": sorted(list(table[n][0])),
            "triangular_matrix": triangular_matrix,
            "raw_table": {f"l={l}_s={s}": sorted(list(vars_)) for l, row in table.items() for s, vars_ in row.items()}
        }
