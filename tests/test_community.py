import csv
import gzip
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from compare.community.subsets import split
from rb import ir
from rb.compiler import Compiler
from rb.language import Program

class Community(unittest.TestCase):
    def test_compiler_hashes(self):
        src=Path('compare/full.root').read_text()
        hashes={name:h for h,name in (s.split() for s in Path('compare/community/inputs.sha256').read_text().splitlines())}
        for group,source in dict(base=src,fast=src,**split(src)).items():
            c=Compiler(Program(ir.encode(source)))
            c.compact_errors=True
            c.specialize=c.fast_returns=group!='fast'
            slot='rootbit' if group=='base' else 'c'
            self.assertEqual(hashlib.sha256(c.build()[0]).hexdigest(),hashes[f'{group}/bin/{slot}/full.so'])

    def test_budget(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'fees.so'
            cmd=[sys.executable,'rootbit.py','examples/v25/fees.root','-o',str(path)]
            subprocess.run(cmd,check=True,capture_output=True)
            n=path.stat().st_size
            subprocess.run(cmd+['--budget-bytes',str(n)],check=True,capture_output=True)
            path.write_bytes(b'unchanged')
            result=subprocess.run(cmd+['--budget-bytes',str(n-1)],capture_output=True)
            self.assertNotEqual(result.returncode,0)
            self.assertIn(b'exceeds budget',result.stderr)
            self.assertEqual(path.read_bytes(),b'unchanged')

    def test_measurements(self):
        counts={k:0 for k in [1,2,9,10,11,12,13,14]}
        with gzip.open('compare/community/cases.csv.gz','rt') as f:
            for row in csv.DictReader(f):
                op=int(row['operation'])
                self.assertEqual(counts[op],int(row['case']))
                counts[op]+=1
                self.assertGreater(min(int(row['crust']),int(row['rootbit'])),0)
        self.assertEqual(set(counts.values()),{10000})
