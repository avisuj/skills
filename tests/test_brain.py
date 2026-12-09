"""Tests for tools/brain.py note naming and linting against the real registry.
Run: python3 -m unittest discover -s tests"""
import os, subprocess, sys, tempfile, unittest

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
BRAIN = os.path.join(ROOT, 'tools', 'brain.py')


def run(*args):
    return subprocess.run([sys.executable, BRAIN, *args], capture_output=True, text=True)


def lint(name, body, owner=None):
    with tempfile.NamedTemporaryFile('w', suffix='.md', delete=False, encoding='utf-8') as f:
        f.write(body); p = f.name
    try: return run('lint', name, p, *(['--owner', owner] if owner else []))
    finally: os.unlink(p)


class Names(unittest.TestCase):
    def test_canonical_name(self):
        r = run('name', 'capability-lattice', 'company=Acme', 'date=2026-12-07')
        self.assertEqual(r.stdout.strip(), 'Capability Lattice: Acme 2026-12-07')

    def test_missing_value_and_unknown_family(self):
        self.assertNotEqual(run('name', 'capability-lattice', 'company=Acme').returncode, 0)
        self.assertNotEqual(run('name', 'nope').returncode, 0)


class Lint(unittest.TestCase):
    NAME = 'Capability Lattice: Acme 2026-12-07'
    BODY = ' '.join(['word'] * 200)

    def test_valid_note_passes(self):
        self.assertEqual(lint(self.NAME, self.BODY, 'capability-lattice').returncode, 0)

    def test_wrong_owner_fails(self):
        r = lint(self.NAME, self.BODY, 'goodreads')
        self.assertEqual(r.returncode, 1); self.assertIn('belongs to', r.stdout)

    def test_email_is_forbidden(self):
        r = lint(self.NAME, self.BODY + ' someone@' + 'acme.com', 'capability-lattice')
        self.assertEqual(r.returncode, 1); self.assertIn('email', r.stdout.lower())

    def test_far_too_short_fails_slightly_short_warns(self):
        self.assertEqual(lint(self.NAME, 'too short', 'capability-lattice').returncode, 1)
        r = lint(self.NAME, ' '.join(['w'] * 140), 'capability-lattice')
        self.assertEqual(r.returncode, 0); self.assertIn('warn', r.stdout)

    def test_unregistered_and_store_names_rejected(self):
        self.assertEqual(lint('Random note', self.BODY).returncode, 1)
        self.assertEqual(lint('skill-store/goodreads/profile', self.BODY).returncode, 1)

    def test_examen_requires_sections_in_order(self):
        name = 'Friday Examen 2026-12-04'
        self.assertEqual(lint(name, '**Friday Examen — Week of Dec 1**\nGratitude: x').returncode, 1)


if __name__ == '__main__':
    unittest.main()
