"""Modul Analisis Ambiguitas Context-Free Grammar.

Menyediakan representasi Pohon Sintaksis (Parse Tree), algoritma Earley Parser
untuk mengekstraksi seluruh pohon penurunan yang valid dari suatu kalimat,
serta pembuktian derivasi paling kiri (leftmost derivation) ganda.
"""

from dataclasses import dataclass
from typing import List, Tuple, Set, Dict, Any, Optional
from src.cfg import CFG, Production


@dataclass
class ParseNode:
    symbol: str
    children: List["ParseNode"]

    def to_bracketed(self) -> str:
        if not self.children:
            return self.symbol
        children_str = " ".join(c.to_bracketed() for c in self.children)
        return f"[{self.symbol} {children_str}]"

    def to_tree_lines(self, prefix: str = "", is_last: bool = True) -> List[str]:
        marker = "└── " if is_last else "├── "
        lines = [f"{prefix}{marker}{self.symbol}"]
        new_prefix = prefix + ("    " if is_last else "│   ")
        for i, child in enumerate(self.children):
            lines.extend(child.to_tree_lines(new_prefix, i == len(self.children) - 1))
        return lines

    def print_tree(self) -> str:
        return "\n".join(self.to_tree_lines())

    def get_leftmost_derivation(self) -> List[str]:
        """Menghasilkan langkah-langkah derivasi paling kiri dari pohon ini."""
        steps = [self.symbol]
        current_sentential = [self]

        def format_sentential(nodes: List[Any]) -> str:
            res = []
            for n in nodes:
                if isinstance(n, ParseNode):
                    if not n.children:
                        res.append(n.symbol)
                    else:
                        res.append(n.symbol)
                else:
                    res.append(str(n))
            return " ".join(res)

        # Melakukan derivasi langkah demi langkah
        # Rekursif ekspansi simbol nonterminal paling kiri
        history = [self.symbol]
        
        def expand_leftmost(node: ParseNode) -> List[str]:
            # Jika leaf (terminal atau epsilon)
            if not node.children:
                return [node.symbol]
            return [node.symbol]

        # Sederhana: lakukan traversal inorder/preorder untuk mendapatkan urutan produksi
        prod_order = []
        def collect_productions(n: ParseNode):
            if n.children:
                rhs = tuple(c.symbol for c in n.children)
                prod_order.append((n.symbol, rhs))
                for c in n.children:
                    collect_productions(c)
        collect_productions(self)

        curr = [self.symbol]
        steps = [" ".join(curr)]
        for head, rhs in prod_order:
            for idx, sym in enumerate(curr):
                if sym == head:
                    replacement = list(rhs)
                    curr = curr[:idx] + replacement + curr[idx+1:]
                    steps.append(" ".join(curr))
                    break
        return steps


@dataclass(frozen=True)
class EarleyItem:
    head: str
    body: Tuple[str, ...]
    dot: int
    origin: int

    @property
    def next_symbol(self) -> Optional[str]:
        if self.dot < len(self.body):
            return self.body[self.dot]
        return None

    @property
    def is_complete(self) -> bool:
        return self.dot >= len(self.body)

    def advance(self) -> "EarleyItem":
        return EarleyItem(self.head, self.body, self.dot + 1, self.origin)


class EarleyAmbiguityParser:
    def __init__(self, cfg: CFG):
        self.cfg = cfg

    def parse_all_trees(self, tokens: List[str]) -> List[ParseNode]:
        """Menjalankan Earley parser dan merekonstruksi SEMUA parse tree yang valid."""
        n = len(tokens)
        chart: List[List[EarleyItem]] = [[] for _ in range(n + 1)]
        item_set: List[Set[EarleyItem]] = [set() for _ in range(n + 1)]

        def add_item(idx: int, item: EarleyItem):
            if item not in item_set[idx]:
                item_set[idx].add(item)
                chart[idx].append(item)

        # Inisialisasi start productions
        for p in self.cfg.get_productions_for(self.cfg.start_symbol):
            add_item(0, EarleyItem(p.head, p.body, 0, 0))

        # Earley parsing loop
        for i in range(n + 1):
            j = 0
            while j < len(chart[i]):
                item = chart[i][j]
                j += 1
                if not item.is_complete:
                    nxt = item.next_symbol
                    if nxt in self.cfg.variables:
                        # Predictor
                        for p in self.cfg.get_productions_for(nxt):
                            add_item(i, EarleyItem(p.head, p.body, 0, i))
                    elif i < n and nxt == tokens[i]:
                        # Scanner
                        add_item(i + 1, item.advance())
                else:
                    # Completer
                    for prev in chart[item.origin]:
                        if not prev.is_complete and prev.next_symbol == item.head:
                            add_item(i, prev.advance())

        # Validasi penerimaan
        successful_roots = [
            item for item in chart[n]
            if item.head == self.cfg.start_symbol and item.origin == 0 and item.is_complete
        ]

        if not successful_roots:
            return []

        # Rekonstruksi seluruh pohon secara rekursif dengan proteksi siklus dan memoization
        memo: Dict[Tuple[str, int, int], List[ParseNode]] = {}
        active_stack: Set[Tuple[str, int, int]] = set()

        def build_trees(head: str, origin: int, end: int) -> List[ParseNode]:
            key = (head, origin, end)
            if key in active_stack:
                return []
            if key in memo:
                return memo[key]

            active_stack.add(key)
            results: List[ParseNode] = []
            for item in chart[end]:
                if item.head == head and item.origin == origin and item.is_complete:
                    body_combinations = match_body(item.body, 0, origin, end)
                    for children in body_combinations:
                        results.append(ParseNode(symbol=head, children=children))

            active_stack.remove(key)
            memo[key] = results
            return results

        def match_body(body: Tuple[str, ...], body_idx: int, curr_origin: int, target_end: int) -> List[List[ParseNode]]:
            if body_idx == len(body):
                return [[]] if curr_origin == target_end else []

            sym = body[body_idx]
            combinations: List[List[ParseNode]] = []

            if sym in self.cfg.variables:
                # Titik potong k antara curr_origin dan target_end
                # Untuk menghindari looping tak berujung pada simbol nonterminal yang sama pada rentang yang sama
                min_k = curr_origin if body_idx > 0 or len(body) == 1 else curr_origin + 1
                for k in range(curr_origin, target_end + 1):
                    sub_trees = build_trees(sym, curr_origin, k)
                    if sub_trees:
                        rem_combs = match_body(body, body_idx + 1, k, target_end)
                        for st in sub_trees:
                            for rc in rem_combs:
                                combinations.append([st] + rc)
            else:
                # Terminal
                if curr_origin < target_end and curr_origin < n and tokens[curr_origin] == sym:
                    term_node = ParseNode(symbol=sym, children=[])
                    rem_combs = match_body(body, body_idx + 1, curr_origin + 1, target_end)
                    for rc in rem_combs:
                        combinations.append([term_node] + rc)
                elif not body: # epsilon
                    if curr_origin == target_end:
                        combinations.append([ParseNode(symbol="ε", children=[])])

            return combinations

        # Rekonstruksi semua root pohon
        all_trees: List[ParseNode] = []
        for r in successful_roots:
            for children in match_body(r.body, 0, 0, n):
                tree = ParseNode(symbol=r.head, children=children)
                # Filter duplikat berbasis bracketed representation
                if not any(t.to_bracketed() == tree.to_bracketed() for t in all_trees):
                    all_trees.append(tree)

        return all_trees


def analyze_grammar_ambiguity(cfg: CFG, sentence: str) -> Dict[str, Any]:
    """Menganalisis apakah suatu kalimat ambigu pada tata bahasa CFG yang diberikan."""
    tokens = sentence.strip().split()
    parser = EarleyAmbiguityParser(cfg)
    trees = parser.parse_all_trees(tokens)

    is_ambiguous = len(trees) > 1
    tree_data = []
    for idx, t in enumerate(trees, start=1):
        tree_data.append({
            "index": idx,
            "bracketed": t.to_bracketed(),
            "ascii_tree": t.print_tree(),
            "leftmost_derivation": t.get_leftmost_derivation()
        })

    return {
        "sentence": sentence,
        "token_count": len(tokens),
        "parse_tree_count": len(trees),
        "is_ambiguous": is_ambiguous,
        "trees": tree_data
    }
