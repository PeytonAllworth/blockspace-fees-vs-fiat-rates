"""Mocked Bitcoin Core RPC tests; no live node or real results."""

from tempfile import TemporaryDirectory
from pathlib import Path
import unittest
from extract_blocks import extract_rows, export


def rpc(method, *args):
    if method == "getblockchaininfo":
        return {"chain": "main", "initialblockdownload": False, "blocks": 100}
    if method == "getblockhash":
        return f"h{args[0]}"
    if method == "getblockstats":
        height = args[0]
        return {"height":height, "blockhash":f"h{height}", "time":1700000000+height,
                "txs":2, "totalfee":1000, "subsidy":625000000,
                "feerate_percentiles":[1,2,3,4,5]}
    if method == "getblock":
        height = int(args[0][1:])
        return {"hash":args[0], "previousblockhash":f"h{height-1}", "weight":2000000}
    raise AssertionError(method)


class TestBlocks(unittest.TestCase):
    def test_units_and_chain(self):
        rows = list(extract_rows(rpc, 5, 6))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["total_fee_sat"], 1000)
        self.assertEqual(rows[0]["feerate_p50_sat_vb"], 3)
        self.assertEqual(rows[0]["block_utilization"], .5)
        self.assertAlmostEqual(rows[0]["fee_share"], 1000/625001000)

    def test_missing_fee_does_not_publish_partial_csv(self):
        def broken(method, *args):
            answer = rpc(method, *args)
            if method == "getblockstats" and args[0] == 6:
                del answer["totalfee"]
            return answer
        with TemporaryDirectory() as directory:
            out = Path(directory)/"block_sample.csv"
            with self.assertRaises(KeyError):
                export(broken, 5, 6, out)
            self.assertFalse(out.exists())
            self.assertFalse(list(out.parent.iterdir()))


if __name__ == "__main__":
    unittest.main()
