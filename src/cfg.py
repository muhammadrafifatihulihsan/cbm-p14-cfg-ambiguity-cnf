"""Modul Representasi Formal Context-Free Grammar (CFG).

Mendefinisikan tupel formal G = (V, Σ, R, S) beserta operasi-operasi dasar:
pembacaan aturan produksi, identifikasi variabel nullable, validasi tata bahasa,
serta pembongkaran bentuk BNF.
"""

from dataclasses import dataclass
from typing import List, Set, Tuple, Dict, Optional
import itertools


@dataclass(frozen=True)
class Production:
    head: str
    body: Tuple[str, ...]

    @property
    def is_epsilon(self) -> bool:
        return len(self.body) == 0 or self.body == ("ε",) or self.body == ("epsilon",)

    @property
    def is_unit(self) -> bool:
        return len(self.body) == 1 and self.body[0].isupper()

    def __repr__(self) -> str:
        body_str = " ".join(self.body) if self.body and not self.is_epsilon else "ε"
        return f"{self.head} -> {body_str}"


class CFG:
    def __init__(
        self,
        variables: Set[str],
        terminals: Set[str],
        productions: List[Production],
        start_symbol: str,
    ):
        self.variables = set(variables)
        self.terminals = set(terminals)
        self.productions = list(productions)
        self.start_symbol = start_symbol
        self._validate()

    def _validate(self):
        if self.start_symbol not in self.variables:
            raise ValueError(f"Simbol awal '{self.start_symbol}' harus ada dalam himpunan variabel V.")
        for p in self.productions:
            if p.head not in self.variables:
                raise ValueError(f"Head produksi '{p.head}' bukan merupakan variabel V.")

    @classmethod
    def from_string(cls, grammar_text: str, start_symbol: Optional[str] = None) -> "CFG":
        """Membuat instance CFG dari representasi teks multiline aturan produksi."""
        lines = [line.strip() for line in grammar_text.strip().splitlines() if line.strip() and not line.strip().startswith("#")]
        raw_productions: List[Production] = []
        variables: Set[str] = set()
        all_symbols: Set[str] = set()

        for line in lines:
            sep = "::=" if "::=" in line else "->"
            if sep not in line:
                continue
            head, body_part = line.split(sep, 1)
            head = head.strip()
            variables.add(head)

            alternatives = [alt.strip() for alt in body_part.split("|")]
            for alt in alternatives:
                tokens = alt.split()
                if not tokens or tokens == ["ε"] or tokens == ["epsilon"] or tokens == ["''"] or tokens == ['""']:
                    raw_productions.append(Production(head=head, body=tuple()))
                else:
                    raw_productions.append(Production(head=head, body=tuple(tokens)))
                    for tok in tokens:
                        all_symbols.add(tok)

        terminals = {s for s in all_symbols if s not in variables and s not in {"ε", "epsilon"}}
        inferred_start = start_symbol if start_symbol else (raw_productions[0].head if raw_productions else "S")

        return cls(
            variables=variables,
            terminals=terminals,
            productions=raw_productions,
            start_symbol=inferred_start,
        )

    def to_string(self) -> str:
        grouped: Dict[str, List[str]] = {}
        for p in self.productions:
            body_str = " ".join(p.body) if p.body and not p.is_epsilon else "ε"
            grouped.setdefault(p.head, []).append(body_str)

        lines = []
        # Let start symbol be first
        heads = [self.start_symbol] + [h for h in grouped.keys() if h != self.start_symbol]
        for h in heads:
            if h in grouped:
                lines.append(f"{h} -> " + " | ".join(grouped[h]))
        return "\n".join(lines)

    def get_productions_for(self, variable: str) -> List[Production]:
        return [p for p in self.productions if p.head == variable]

    def find_nullable(self) -> Set[str]:
        """Menemukan seluruh variabel nullable (A =>* ε)."""
        nullable = set()
        changed = True
        while changed:
            changed = False
            for p in self.productions:
                if p.head not in nullable:
                    if p.is_epsilon or all(sym in nullable for sym in p.body):
                        nullable.add(p.head)
                        changed = True
        return nullable

    def is_in_cnf(self) -> Tuple[bool, List[str]]:
        """Memeriksa apakah tata bahasa telah memenuhi Chomsky Normal Form (CNF)."""
        violations = []
        for p in self.productions:
            if p.is_epsilon:
                if p.head != self.start_symbol:
                    violations.append(f"{p}: Produksi epsilon hanya diizinkan untuk start symbol.")
                # pastikan start symbol tidak muncul di RHS
                for other in self.productions:
                    if self.start_symbol in other.body:
                        violations.append(f"{p}: Simbol awal {self.start_symbol} muncul di sisi kanan.")
            elif len(p.body) == 1:
                sym = p.body[0]
                if sym not in self.terminals and not (sym.islower() or sym in {"+", "-", "*", "/", "(", ")", ";"}):
                    violations.append(f"{p}: Produksi berpanjang 1 harus berupa terminal.")
            elif len(p.body) == 2:
                b1, b2 = p.body
                if b1 not in self.variables or b2 not in self.variables:
                    violations.append(f"{p}: Produksi berpanjang 2 harus berupa dua variabel nonterminal.")
            else:
                violations.append(f"{p}: Panjang RHS lebih dari 2 ({len(p.body)}).")
        return (len(violations) == 0, violations)
