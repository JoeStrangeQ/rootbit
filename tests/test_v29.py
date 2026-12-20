import csv
import gzip
import hashlib
from pathlib import Path
import struct
import unittest

from rb import ir
from rb.compiler import Compiler
from rb.language import Program


class Adaptive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c=Compiler(Program(ir.encode(Path('compare/full.root').read_text())))
        c.adaptive=c.compact_errors=c.live_alloc=c.paired=True
        cls.binary=c.build()[0]

    def test_replay_identity(self):
        hashes=Path('compare/adaptive.sha256').read_text().splitlines()
        self.assertIn(hashlib.sha256(self.binary).hexdigest()+'  bin/rootbit/full.so',hashes)

    def test_certificate_rejects_mutations(self):
        try:
            from rb.pairproof import certify
        except ModuleNotFoundError:
            self.skipTest('requires verifier')
        code=list(struct.iter_unpack('<BBhi',self.binary[120:]))
        start=certify(code)
        for i,k in [(2,2),(4,3),(23,2),(50,3),(79,3),(88,2),(120,2),(141,3)]:
            changed=code.copy()
            row=list(code[start+i])
            row[k]+=1
            changed[start+i]=tuple(row)
            with self.assertRaises(ValueError):
                certify(changed)

    def test_paired_ranks(self):
        wins=0
        shared={}
        with gzip.open('compare/adaptive.csv.gz','rt') as f:
            rows=csv.DictReader(f)
            ports=rows.fieldnames[3:-2]
            for op in range(1,15):
                delta=0
                for i in range(10000):
                    row=next(rows)
                    self.assertEqual((int(row['operation']),int(row['case'])),(op,i))
                    cu=int(row['rootbit'])
                    wins+=all(cu<int(row[k]) for k in ports)
                    self.assertEqual(bool(row['crust']),op in (1,2) or op>=9)
                    if row['crust']:
                        delta+=cu-int(row['crust'])
                        shared[op]=delta
            self.assertIsNone(next(rows,None))
        self.assertEqual(wins,140000)
        self.assertEqual([i for i in shared if shared[i]<0],[2])
        self.assertEqual([i for i in shared if shared[i]==0],[10])
