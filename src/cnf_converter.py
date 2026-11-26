"""Modul Transformasi Context-Free Grammar ke Chomsky Normal Form (CNF).

Mengimplementasikan algoritma transformasi baku 5 tahap:
1. Start Symbol Augmentation (Penambahan simbol awal S0)
2. Eliminasi Produksi Epsilon (ε-elimination)
3. Eliminasi Produksi Unit (A -> B)
4. Eliminasi Simbol Tak Berguna (Useless symbols: non-generating & unreachable)
5. Binarisasi Aturan dan Pengikatan Terminal Campuran
"""

from typing import List, Set, Tuple, Dict, Any, Optional
import itertools
from src.cfg import CFG, Production


class CNFConverter:
    def __init__(self, cfg: CFG):
        self.original_cfg = cfg
        self.trace: Dict[str, Any] = {}

    def convert(self) -> Tuple[CFG, Dict[str, Any]]:
        """Mengeksekusi transformasi 5-tahap ke CNF secara berurutan."""
        # Tahap 1: Simbol Awal Baru
        step1_cfg, trace1 = self._step1_start_symbol(self.original_cfg)
        
        # Tahap 2: Eliminasi Epsilon
        step2_cfg, trace2 = self._step2_eliminate_epsilon(step1_cfg)
        
        # Tahap 3: Eliminasi Unit
        step3_cfg, trace3 = self._step3_eliminate_unit(step2_cfg)
        
        # Tahap 4: Eliminasi Useless Symbols
        step4_cfg, trace4 = self._step4_eliminate_useless(step3_cfg)
        
        # Tahap 5: Binarisasi dan Pengikatan Terminal
        step5_cfg, trace5 = self._step5_binarize_and_terminals(step4_cfg)

        is_valid_cnf, violations = step5_cfg.is_in_cnf()
        
        full_trace = {
            "step1_start": trace1,
            "step2_epsilon": trace2,
            "step3_unit": trace3,
            "step4_useless": trace4,
            "step5_binarize": trace5,
            "is_valid_cnf": is_valid_cnf,
            "cnf_violations": violations,
            "initial_rule_count": len(self.original_cfg.productions),
            "final_rule_count": len(step5_cfg.productions),
            "initial_variable_count": len(self.original_cfg.variables),
            "final_variable_count": len(step5_cfg.variables)
        }
        self.trace = full_trace
        return step5_cfg, full_trace

    def _step1_start_symbol(self, cfg: CFG) -> Tuple[CFG, Dict[str, Any]]:
        """Menambahkan simbol awal baru S0 -> S untuk menjamin simbol awal tidak di RHS."""
        new_start = "S0"
        while new_start in cfg.variables or new_start in cfg.terminals:
            new_start += "_"

        new_prods = [Production(head=new_start, body=(cfg.start_symbol,))] + list(cfg.productions)
        new_vars = set(cfg.variables) | {new_start}

        new_cfg = CFG(
            variables=new_vars,
            terminals=set(cfg.terminals),
            productions=new_prods,
            start_symbol=new_start
        )
        trace = {
            "added_start_symbol": new_start,
            "original_start": cfg.start_symbol,
            "rule_count": len(new_prods)
        }
        return new_cfg, trace

    def _step2_eliminate_epsilon(self, cfg: CFG) -> Tuple[CFG, Dict[str, Any]]:
        """Mengeliminasi produksi epsilon dengan mencari variabel nullable dan permutasi kombinasi."""
        nullable = cfg.find_nullable()
        new_prods: Set[Production] = set()

        for p in cfg.productions:
            if p.is_epsilon:
                continue

            # Cari posisi simbol nullable di RHS
            nullable_indices = [idx for idx, sym in enumerate(p.body) if sym in nullable]

            # Bentuk seluruh kombinasi subset dari nullable indices untuk dihapus
            for r in range(len(nullable_indices) + 1):
                for drop_indices in itertools.combinations(nullable_indices, r):
                    new_body = tuple(sym for idx, sym in enumerate(p.body) if idx not in drop_indices)
                    if new_body:
                        new_prods.add(Production(head=p.head, body=new_body))

        # Jika start symbol adalah nullable, tambahkan S0 -> ε
        if cfg.start_symbol in nullable:
            new_prods.add(Production(head=cfg.start_symbol, body=tuple()))

        new_cfg = CFG(
            variables=set(cfg.variables),
            terminals=set(cfg.terminals),
            productions=list(new_prods),
            start_symbol=cfg.start_symbol
        )
        trace = {
            "nullable_variables": sorted(list(nullable)),
            "rule_count_after_epsilon_removal": len(new_prods)
        }
        return new_cfg, trace

    def _step3_eliminate_unit(self, cfg: CFG) -> Tuple[CFG, Dict[str, Any]]:
        """Mengeliminasi produksi unit A -> B melalui pembentukan transitive closure pasangan unit."""
        # Hitung Unit(A) untuk setiap variabel
        unit_pairs: Dict[str, Set[str]] = {v: {v} for v in cfg.variables}
        changed = True
        while changed:
            changed = False
            for p in cfg.productions:
                if len(p.body) == 1 and p.body[0] in cfg.variables:
                    a = p.head
                    b = p.body[0]
                    before_len = len(unit_pairs[a])
                    unit_pairs[a].update(unit_pairs[b])
                    if len(unit_pairs[a]) > before_len:
                        changed = True

        new_prods: Set[Production] = set()
        # Untuk setiap variabel A dan B in Unit(A), jika B -> alpha (non-unit), maka A -> alpha
        for a, reachable_vars in unit_pairs.items():
            for b in reachable_vars:
                for p in cfg.get_productions_for(b):
                    if not (len(p.body) == 1 and p.body[0] in cfg.variables):
                        new_prods.add(Production(head=a, body=p.body))

        new_cfg = CFG(
            variables=set(cfg.variables),
            terminals=set(cfg.terminals),
            productions=list(new_prods),
            start_symbol=cfg.start_symbol
        )
        trace = {
            "unit_pairs": {k: sorted(list(v)) for k, v in unit_pairs.items() if len(v) > 1},
            "rule_count_after_unit_removal": len(new_prods)
        }
        return new_cfg, trace

    def _step4_eliminate_useless(self, cfg: CFG) -> Tuple[CFG, Dict[str, Any]]:
        """Mengeliminasi simbol yang tidak generating dan simbol yang tidak reachable."""
        # 4a: Generating Symbols (Variabel yang dapat menurunkan string terminal)
        generating: Set[str] = set()
        changed = True
        while changed:
            changed = False
            for p in cfg.productions:
                if p.head not in generating:
                    if all(sym in cfg.terminals or sym in generating or sym == "ε" for sym in p.body):
                        generating.add(p.head)
                        changed = True

        gen_prods = [
            p for p in cfg.productions
            if p.head in generating and all(sym in cfg.terminals or sym in generating or sym == "ε" for sym in p.body)
        ]
        gen_vars = set(generating)

        # 4b: Reachable Symbols (Simbol yang dapat dijangkau dari start symbol)
        reachable_vars: Set[str] = {cfg.start_symbol}
        reachable_terms: Set[str] = set()
        changed = True
        while changed:
            changed = False
            for p in gen_prods:
                if p.head in reachable_vars:
                    for sym in p.body:
                        if sym in gen_vars and sym not in reachable_vars:
                            reachable_vars.add(sym)
                            changed = True
                        elif sym in cfg.terminals and sym not in reachable_terms:
                            reachable_terms.add(sym)
                            changed = True

        useful_prods = [
            p for p in gen_prods
            if p.head in reachable_vars and all(sym in reachable_vars or sym in reachable_terms or sym == "ε" for sym in p.body)
        ]

        eliminated_vars = (cfg.variables - reachable_vars)

        new_cfg = CFG(
            variables=set(reachable_vars),
            terminals=set(reachable_terms),
            productions=useful_prods,
            start_symbol=cfg.start_symbol
        )
        trace = {
            "generating_variables": sorted(list(generating)),
            "reachable_variables": sorted(list(reachable_vars)),
            "eliminated_variables": sorted(list(eliminated_vars)),
            "rule_count_after_useless_removal": len(useful_prods)
        }
        return new_cfg, trace

    def _step5_binarize_and_terminals(self, cfg: CFG) -> Tuple[CFG, Dict[str, Any]]:
        """Mengganti terminal pada produksi panjang dan memecah produksi berpanjang >= 3 menjadi biner."""
        terminal_map: Dict[str, str] = {}
        aux_counter = 1
        new_prods: List[Production] = []
        all_vars = set(cfg.variables)

        # Fungsi pembantu untuk membuat variabel terminal baru
        def get_terminal_var(t: str) -> str:
            nonlocal aux_counter
            if t not in terminal_map:
                v = f"T_{t}" if t.isalnum() else f"T_op{aux_counter}"
                while v in all_vars:
                    v = f"T_{t}_{aux_counter}"
                    aux_counter += 1
                terminal_map[t] = v
                all_vars.add(v)
                new_prods.append(Production(head=v, body=(t,)))
            return terminal_map[t]

        # 5a: Ganti terminal pada aturan berpanjang >= 2
        intermediate_prods: List[Production] = []
        for p in cfg.productions:
            if len(p.body) >= 2:
                new_body = []
                for sym in p.body:
                    if sym in cfg.terminals:
                        new_body.append(get_terminal_var(sym))
                    else:
                        new_body.append(sym)
                intermediate_prods.append(Production(head=p.head, body=tuple(new_body)))
            else:
                intermediate_prods.append(p)

        # 5b: Binarisasi aturan berpanjang >= 3
        bin_counter = 1
        final_prods: List[Production] = list(new_prods) # sertakan T -> a

        for p in intermediate_prods:
            if len(p.body) <= 2:
                final_prods.append(p)
            else:
                current_head = p.head
                symbols = list(p.body)
                while len(symbols) > 2:
                    first = symbols.pop(0)
                    new_var = f"C_{bin_counter}"
                    while new_var in all_vars:
                        bin_counter += 1
                        new_var = f"C_{bin_counter}"
                    all_vars.add(new_var)
                    bin_counter += 1
                    final_prods.append(Production(head=current_head, body=(first, new_var)))
                    current_head = new_var
                final_prods.append(Production(head=current_head, body=tuple(symbols)))

        new_cfg = CFG(
            variables=all_vars,
            terminals=set(cfg.terminals),
            productions=final_prods,
            start_symbol=cfg.start_symbol
        )
        trace = {
            "terminal_variables_created": terminal_map,
            "binarized_variables_count": bin_counter - 1,
            "final_cnf_rule_count": len(final_prods)
        }
        return new_cfg, trace
