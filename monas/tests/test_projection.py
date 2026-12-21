import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from coherence import documentary_monad,triangulate
class TestMonad(unittest.TestCase):
    def test_projection(self):
        a=documentary_monad([1,-1,1],[(np.array([[1,-1,0],[0,1,-1]]),np.eye(2))])
        P,Q=a["projector"],a["residual_projector"]
        self.assertTrue(np.allclose(P@P,P))
        self.assertTrue(np.allclose(Q@Q,Q))
        self.assertTrue(np.allclose(P@Q,0))
        self.assertTrue(np.allclose(a["invariant"],[1/3]*3))
        self.assertLess(a["reconstruction_error"],1e-12)
    def test_unknown(self):
        a=triangulate([dict(proposition="p",ontology="textual",source="s",locus="l",family="f",status="erased")])
        self.assertEqual(a["p"]["status"],"unobserved")
if __name__=="__main__": unittest.main()
