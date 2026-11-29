"""Unit fixtures test software behavior only; never used for training or reported ASIC metrics."""
import unittest,torch
from engine import quote
from model import Network
from analysis import audit_report
from optimize import feasible
class Core(unittest.TestCase):
    def test_quote(self):self.assertEqual(quote('$x[0]'),'"\\$x\\[0\\]"')
    def test_network(self):
        for graph in [True,False]:
            m=Network(graph);x=torch.zeros(3,4);e=torch.tensor([[0,1],[1,2]]);c=torch.zeros(2,8);y=m(x,e,torch.tensor([0,2]),c);self.assertEqual(tuple(y.shape),(2,));y.sum().backward()
    def test_audit(self):
        rows=[dict(target=3,proxy=1,slack=-1,seconds=.1),dict(target=1,proxy=3,slack=-2,seconds=.1)];self.assertEqual(audit_report(rows)['proxy_regret'],2)
    def test_guard(self):
        r=dict(target=1,wns_before=-2,wns_after=-1,hold_before=0,hold_after=-.1,area_delta=1);self.assertFalse(feasible(r,2));r['hold_after']=0;self.assertTrue(feasible(r,2))
if __name__=='__main__':unittest.main()
