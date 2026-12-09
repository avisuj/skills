"""Behavior tests for tools/store.py: round trips, slicing, and the failure cases that used to be silent.
Run: python3 -m unittest discover -s tests"""
import csv, io, json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
STORE = os.path.join(ROOT, 'tools', 'store.py')
LAYOUT = {
    "skill": "t",
    "files": [
        {"file": "data/a.csv", "fmt": "csv", "key": "a", "group": "g"},
        {"file": "data/p.json", "fmt": "json", "records": [{"key": "p", "path": "x"}, {"key": "rest", "rest": True}]},
        {"file": "data/n.md", "fmt": "text", "key": "n"},
    ],
    "operations": {"go": {"read": ["a"], "write": ["a"]}},
}


def run(*args, ok=True):
    r = subprocess.run([sys.executable, STORE, *args], capture_output=True, text=True)
    if ok and r.returncode: raise AssertionError(r.stderr)
    return r


class Base(unittest.TestCase):
    def setUp(self):
        self._t = tempfile.TemporaryDirectory(); self.d = self._t.name
        self.layout = os.path.join(self.d, 'layout.json'); json.dump(LAYOUT, open(self.layout, 'w'))
        self.work = os.path.join(self.d, 'work'); os.makedirs(os.path.join(self.work, 'data'))
    def tearDown(self): self._t.cleanup()
    def put(self, name, text): open(os.path.join(self.work, 'data', name), 'w', encoding='utf-8', newline='').write(text)
    def split(self, out, *flags):
        r = run('split', self.layout, self.work, os.path.join(self.d, out), '--date', '2026-01-01', *flags)
        return json.loads(r.stdout)
    def bundle_from(self, out, bundle):
        os.makedirs(os.path.join(self.d, bundle), exist_ok=True)
        for f in os.listdir(os.path.join(self.d, out)):
            if f.endswith('.json'):
                with open(os.path.join(self.d, out, f), encoding='utf-8') as src: txt = src.read()
                with open(os.path.join(self.d, bundle, f), 'w', encoding='utf-8') as dst: dst.write(txt)
        return os.path.join(self.d, bundle)


class RoundTrip(Base):
    def test_split_assemble_roundtrip(self):
        self.put('a.csv', 'g,v\nx,1\ny,2\nx,3\n'); self.put('p.json', '{"x": {"k": 1}, "z": 2}'); self.put('n.md', 'héllo\n')
        self.split('out1', '--new')
        b = self.bundle_from('out1', 'b1')
        out = os.path.join(self.d, 'rebuilt'); run('assemble', self.layout, b, out)
        self.assertEqual(open(os.path.join(out, 'data/n.md'), encoding='utf-8').read(), 'héllo\n')
        self.assertEqual(json.load(open(os.path.join(out, 'data/p.json'))), {"x": {"k": 1}, "z": 2})
        rows = sorted(csv.reader(io.StringIO(open(os.path.join(out, 'data/a.csv')).read())))
        self.assertEqual(rows, sorted([['g', 'v'], ['x', '1'], ['x', '3'], ['y', '2']]))

    def test_unchanged_records_are_skipped_and_rev_increments(self):
        self.put('n.md', 'one'); self.put('p.json', '{"x":1}'); self.put('a.csv', 'g,v\nx,1\n')
        self.split('o1', '--new'); b = self.bundle_from('o1', 'b')
        self.assertEqual(self.split('o2', '--base', b)['writes'], [])
        self.put('n.md', 'two')
        w = self.split('o3', '--base', b)['writes']
        self.assertEqual([(x['name'], x['rev']) for x in w], [('skill-store/t/n', 2)])

    def test_large_record_is_sliced_and_reassembled(self):
        big = 'é"\\' * 9000  # escaping grows the JSON, which slicing must account for
        self.put('n.md', big)
        w = self.split('o', '--new')['writes']
        self.assertGreater(len(w), 1)
        self.assertTrue(all(x['chars'] <= 12000 for x in w))
        b = self.bundle_from('o', 'b'); out = os.path.join(self.d, 'r'); run('assemble', self.layout, b, out)
        self.assertEqual(open(os.path.join(out, 'data/n.md'), encoding='utf-8').read(), big)

    def test_missing_part_is_detected(self):
        self.put('n.md', 'é' * 20000); w = self.split('o', '--new')['writes']
        b = self.bundle_from('o', 'b'); os.remove(os.path.join(b, os.path.basename(w[-1]['file'])))
        r = run('check', self.layout, b, ok=False)
        self.assertNotEqual(r.returncode, 0); self.assertIn('parts', r.stderr)

    def test_removed_record_becomes_tombstone(self):
        self.put('n.md', 'x'); self.put('p.json', '{"x":1}'); self.put('a.csv', 'g,v\nx,1\ny,2\n')
        self.split('o1', '--new'); b = self.bundle_from('o1', 'b')
        self.put('a.csv', 'g,v\nx,1\n')
        w = self.split('o2', '--base', b)['writes']
        self.assertTrue(any(x['action'] == 'tombstone' and x['name'].startswith('skill-store/t/a/y') for x in w))


class FailsLoudly(Base):
    def test_split_requires_base_or_new(self):
        self.put('n.md', 'x')
        r = run('split', self.layout, self.work, os.path.join(self.d, 'o'), ok=False)
        self.assertNotEqual(r.returncode, 0); self.assertIn('--base', r.stderr)

    def test_base_and_new_conflict(self):
        self.put('n.md', 'x')
        r = run('split', self.layout, self.work, os.path.join(self.d, 'o'), '--base', self.d, '--new', ok=False)
        self.assertNotEqual(r.returncode, 0)

    def test_flag_without_value(self):
        r = run('split', self.layout, self.work, os.path.join(self.d, 'o'), '--base', ok=False)
        self.assertNotEqual(r.returncode, 0); self.assertIn('needs a value', r.stderr)

    def test_empty_csv_is_a_clear_error(self):
        self.put('a.csv', '')
        r = run('split', self.layout, self.work, os.path.join(self.d, 'o'), '--new', ok=False)
        self.assertIn('empty CSV', r.stderr); self.assertNotIn('Traceback', r.stderr)

    def test_ragged_csv_row_is_rejected(self):
        self.put('a.csv', 'g,v\nx,1\n3\n')
        r = run('split', self.layout, self.work, os.path.join(self.d, 'o'), '--new', ok=False)
        self.assertIn('columns', r.stderr); self.assertNotIn('Traceback', r.stderr)

    def test_unknown_group_column(self):
        self.put('a.csv', 'h,v\nx,1\n')
        r = run('split', self.layout, self.work, os.path.join(self.d, 'o'), '--new', ok=False)
        self.assertIn('group column', r.stderr)

    def test_parts_with_different_revs(self):
        self.put('n.md', 'é' * 20000); w = self.split('o', '--new')['writes']
        b = self.bundle_from('o', 'b'); f = os.path.join(b, os.path.basename(w[0]['file']))
        e = json.load(open(f)); e['rev'] = 9; json.dump(e, open(f, 'w'))
        self.assertNotEqual(run('check', self.layout, b, ok=False).returncode, 0)


if __name__ == '__main__':
    unittest.main()
