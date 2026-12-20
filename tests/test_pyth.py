import base64
import hashlib
import struct
import unittest
from protocols.pyth_snapshot import decode, RECEIVER


class PriceTest(unittest.TestCase):
    def test_full_price(self):
        data = bytearray(134)
        data[:8] = hashlib.sha256(b"account:PriceUpdateV2").digest()[:8]
        data[40] = 1
        struct.pack_into("<qQiq", data, 73, 1000000, 100, -6, 90)
        def read(now):
            return decode(dict(owner=RECEIVER, executable=False,
                               data=[base64.b64encode(data), "base64"]), bytes(32), now)
        self.assertEqual(read(110)["price"], 1000000)
        for now in [89, 111]:
            with self.assertRaises(ValueError):
                read(now)
        data[40] = 0
        with self.assertRaises(ValueError):
            read(100)
