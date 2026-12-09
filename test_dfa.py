import unittest
from itertools import product
from dfa import *
class CompressionTests(unittest.TestCase):
    def test_example(self):
        d=example()
        for mode in (False,True):
            c=compress(d,mode)
            self.assertTrue(verify(d,c)); self.assertEqual(c.size,8)
    def test_all_short_words(self):
        d=example()
        for mode in (False,True):
            c=compress(d,mode)
            for n in range(5):
                for w in product(d.alphabet,repeat=n): self.assertEqual(d.accepts(w),c.accepts(w))
    def test_random_tables(self):
        for seed in range(10):
            d=synthetic(50,seed)
            dense=compress(d); sparse=compress(d,True,seed=seed)
            self.assertTrue(verify(d,dense)); self.assertTrue(verify(d,sparse))
            self.assertLessEqual(dense.size,sparse.size)
    def test_single_state(self):
        d=DFA(('a',),[{'a':0}],0,{0})
        self.assertTrue(verify(d,compress(d,True,k=1)))
    def test_invalid_table(self):
        with self.assertRaises(ValueError): DFA(('a',),[{}],0,set())
    def test_sparse_reproducible(self):
        d=synthetic(100)
        self.assertEqual(candidate_edges(d,True),candidate_edges(d,True))
    def test_nonzero_start(self):
        d=example(); d.start=2
        self.assertTrue(verify(d,compress(d,True)))
    def test_disjoint_rows(self):
        d=DFA(('a','b'),[{'a':0,'b':0},{'a':1,'b':1}],0,{1})
        self.assertTrue(verify(d,compress(d)))
if __name__=='__main__': unittest.main()
