"""Independent educational implementation of Sections 4 and 5 of Bille et al."""
from collections import defaultdict, deque
from itertools import combinations
from random import Random
from dataclasses import dataclass

@dataclass
class DFA:
    alphabet: tuple
    rows: list
    start: int
    finals: set

    def __post_init__(self):
        n = len(self.rows)
        if not n or not self.alphabet or len(set(self.alphabet)) != len(self.alphabet):
            raise ValueError('Nonempty states and unique alphabet required')
        if not 0 <= self.start < n or not self.finals <= set(range(n)):
            raise ValueError('Invalid start or final states')
        if any(set(row) != set(self.alphabet) or any(not isinstance(v,int) or not 0 <= v < n for v in row.values()) for row in self.rows):
            raise ValueError('A total transition table is required')

    def accepts(self, word):
        u = self.start
        for c in word:
            u = self.rows[u][c]
        return u in self.finals

@dataclass
class Compressed:
    rows: list
    default: dict
    start: int
    finals: set
    edges: int

    def step(self, u, c):
        # A default edge does not consume the input symbol.
        while c not in self.rows[u]:
            u = self.default[u]
        return self.rows[u][c]

    def accepts(self, word):
        u = self.start
        for c in word:
            u = self.step(u, c)
        return u in self.finals

    @property
    def size(self):
        return sum(map(len, self.rows)) + len(self.default)


def similarity(dfa, u, v):
    return sum(dfa.rows[u][c] == dfa.rows[v][c] for c in dfa.alphabet)


def candidate_edges(dfa, sparse=False, k=2, r=16, seed=42):
    n = len(dfa.rows)
    if not sparse:
        return set(combinations(range(n), 2))
    if not 1 <= k <= len(dfa.alphabet) or r < 1:
        raise ValueError('Require 1 <= k <= alphabet size and r >= 1')
    rng = Random(seed)
    # Initial star ensures that the sparse graph is connected.
    edges = {tuple(sorted((dfa.start, u))) for u in range(n) if u != dfa.start}
    for _ in range(r):
        chars = rng.sample(dfa.alphabet, k)
        buckets = defaultdict(list)
        for u, row in enumerate(dfa.rows):
            # Tuple keys implement exact equality of sampled signatures.
            buckets[tuple(row[c] for c in chars)].append(u)
        for group in buckets.values():
            if len(group) < 2:
                continue
            for i, u in enumerate(group):
                j = rng.randrange(len(group)-1)
                v = group[j + (j >= i)]
                edges.add(tuple(sorted((u, v))))
    return edges


def maximum_tree(n, weighted):
    parent = list(range(n)); rank = [0]*n
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    tree = [[] for _ in range(n)]
    for w, u, v in sorted(weighted, key=lambda e: (-e[0],e[1],e[2])):
        a,b = find(u),find(v)
        if a == b:
            continue
        if rank[a] < rank[b]: a,b = b,a
        parent[b] = a
        if rank[a] == rank[b]: rank[a] += 1
        tree[u].append(v); tree[v].append(u)
    return tree


def orient_center(tree):
    # Peel leaves to obtain a center of the unweighted tree in O(n).
    n = len(tree); degree = list(map(len,tree))
    leaves = deque(i for i,d in enumerate(degree) if d <= 1)
    remaining = n
    while remaining > 2:
        count = len(leaves); remaining -= count
        for _ in range(count):
            u = leaves.popleft(); degree[u] = 0
            for v in tree[u]:
                if degree[v] > 0:
                    degree[v] -= 1
                    if degree[v] == 1: leaves.append(v)
    root = min(leaves)
    default = {}; seen = {root}; q = deque([root])
    while q:
        u = q.popleft()
        for v in tree[u]:
            if v not in seen:
                seen.add(v); default[v] = u; q.append(v)
    return default


def compress(dfa, sparse=False, k=2, r=16, seed=42):
    edges = candidate_edges(dfa,sparse,k,r,seed)
    tree = maximum_tree(len(dfa.rows),[(similarity(dfa,u,v),u,v) for u,v in edges])
    default = orient_center(tree)
    rows = []
    for u,row in enumerate(dfa.rows):
        rows.append({c:v for c,v in row.items() if u not in default or dfa.rows[default[u]][c] != v})
    return Compressed(rows,default,dfa.start,set(dfa.finals),len(edges))


def verify(dfa, compressed):
    # Equality of every state/symbol transition plus unchanged start/finals
    # implies equivalence for ALL strings by induction on string length.
    return dfa.start == compressed.start and dfa.finals == compressed.finals and all(compressed.step(u,c) == row[c] for u,row in enumerate(dfa.rows) for c in dfa.alphabet)


def example():
    return DFA(tuple('abcd'),[dict(zip('abcd',r)) for r in [(1,2,2,0),(1,2,2,1),(1,2,2,2)]],0,{2})


def synthetic(n, seed=42):
    rng = Random(seed); alphabet = tuple('abcdefgh')
    templates = [[rng.randrange(n) for _ in alphabet] for _ in range(8)]
    rows=[]
    for i in range(n):
        row = templates[i%8].copy(); row[rng.randrange(8)] = rng.randrange(n)
        rows.append(dict(zip(alphabet,row)))
    return DFA(alphabet, rows, 0, {n-1})

if __name__ == '__main__':
    d = example()
    print('Original table:',d.rows)
    for sparse in (False,True):
        c = compress(d,sparse)
        print('Sparse' if sparse else 'Dense', 'rows:',c.rows,'defaults:',c.default,'size:',c.size,'equivalent:',verify(d,c))
        for word in ('','a','b','ad','abc','dddd'):
            print(repr(word),d.accepts(word),c.accepts(word))
