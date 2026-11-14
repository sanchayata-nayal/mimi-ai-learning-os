"""Acceptance examples for the learner. They fail until the scaffold is built."""
import unittest
from vector_ops import dot_product,numpy_dot
class VectorTests(unittest.TestCase):
    def test_small_hand_trace(self):self.assertEqual(dot_product([1,2],[3,4]),11)
    def test_empty(self):self.assertEqual(dot_product([],[]),0)
    def test_negative(self):self.assertEqual(dot_product([-1,2],[3,-4]),-11)
    def test_lengths(self):
        with self.assertRaises(ValueError):dot_product([1],[1,2])
    def test_numpy_agrees(self):self.assertAlmostEqual(numpy_dot([.5,2],[4,3]),8)
if __name__=='__main__':unittest.main()
