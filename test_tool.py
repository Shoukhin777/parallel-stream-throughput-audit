# Created and owned by Shoukhin.
import unittest
from tool import audit

def s(i,a,b,n):return dict(id=i,start_ns=a,end_ns=b,bytes=n)
def run(*streams):return audit({"streams":list(streams)})

class Tests(unittest.TestCase):
    def test_simultaneous(self):
        r=run(s("a",0,1000000000,1000000),s("b",0,1000000000,2000000))
        self.assertEqual(r["wall_span_payload_bps"],24000000)
        self.assertEqual(r["peak_concurrency"],2)
        self.assertEqual(r["mean_concurrency_over_span"],2)
    def test_partial_overlap(self):
        r=run(s("a",0,10,10),s("b",5,15,20))
        self.assertEqual(r["active_interval_ns"],15)
        self.assertEqual(r["wall_span_payload_bps"],16000000000)
        self.assertAlmostEqual(r["mean_concurrency_over_span"],4/3)
    def test_gap(self):
        r=run(s("a",0,10,10),s("b",20,30,10))
        self.assertEqual(r["idle_interval_ns"],10)
        self.assertEqual(r["active_interval_payload_bps"],8000000000)
        self.assertEqual(r["peak_concurrency"],1)
    def test_touching(self):
        r=run(s("a",0,10,10),s("b",10,20,10))
        self.assertEqual(r["peak_concurrency"],1)
        self.assertEqual(r["active_interval_ns"],20)
    def test_nested(self):
        r=run(s("a",0,100,100),s("b",20,30,0),s("c",25,60,20))
        self.assertEqual(r["peak_concurrency"],3)
        self.assertEqual(r["total_bytes"],120)
    def test_zero_bytes(self):
        self.assertEqual(run(s("a",0,1,0))["wall_span_payload_bps"],0)
    def test_order(self):
        a=s("a",0,1,1);b=s("b",1,3,2)
        self.assertEqual(run(a,b),run(b,a))
    def test_invalid(self):
        for streams in ([],[s("a",0,0,1)],[s("a",1,0,1)],[s("a",0,1,-1)],[s("a",True,1,1)],[s("",0,1,1)],[s("a",0,1,1)]*2):
            with self.assertRaises(ValueError):audit({"streams":streams})
    def test_exact_large(self):
        n=2**63-1
        self.assertEqual(run(s("a",0,n,n))["wall_span_payload_bps"],8000000000)
