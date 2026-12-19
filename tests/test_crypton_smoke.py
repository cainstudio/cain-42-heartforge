import sys, os, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from crypton.math_primitives import egcd, modinv, gf2_solve, lll_reduce
from crypton.toy_ciphers import toy_spn_encrypt, toy_spn_decrypt, toy_feistel_encrypt, toy_feistel_decrypt
from crypton.benchmark import run_benchmarks
from fractions import Fraction

class TestSmoke(unittest.TestCase):
    def test_egcd(self):
        g,x,y = egcd(240,46)
        self.assertEqual(g,2)
        self.assertEqual(240*x+46*y, g)

    def test_modinv(self):
        self.assertEqual(modinv(3,11), 4)

    def test_gf2(self):
        A=[[1,1,0],[0,1,1],[1,0,1]]; b=[1,0,1]
        x=gf2_solve(A,b)
        self.assertIsNotNone(x)
        for i in range(3):
            self.assertEqual(sum(A[i][j]*x[j] for j in range(3))%2, b[i])

    def test_spn_roundtrip(self):
        for k in [0x2D55, 0]:
            for pt in [0, 0x1234, 0xFFFF]:
                self.assertEqual(toy_spn_decrypt(toy_spn_encrypt(pt,k),k), pt)

    def test_feistel_roundtrip(self):
        for k in [0xA55A, 0]:
            for pt in [0, 0xBEEF]:
                self.assertEqual(toy_feistel_decrypt(toy_feistel_encrypt(pt,k),k), pt)

    def test_lll(self):
        red = lll_reduce([[Fraction(1),Fraction(1)],[Fraction(1),Fraction(2)]])
        self.assertEqual(len(red),2)

    def test_benchmark_suite(self):
        res = run_benchmarks()
        self.assertTrue(res["all_passed"], f"failed={res['failed']}")

if __name__ == '__main__':
    unittest.main()
