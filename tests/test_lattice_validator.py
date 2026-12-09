"""Tests for skills/capability-lattice/scripts/validate_lattice.py. Run: python3 -m unittest discover -s tests"""
import copy, importlib.util, os, unittest

P = os.path.join(os.path.dirname(__file__), '..', 'skills', 'capability-lattice', 'scripts', 'validate_lattice.py')
spec = importlib.util.spec_from_file_location('vl', P); vl = importlib.util.module_from_spec(spec); spec.loader.exec_module(vl)

HEAD = ['#', 'Lattice Reference (Row x Column)', 'Value Score', 'Company Initiative', 'Calculation Basis', '$ Impact (Est.)']


def good():
    sc = [HEAD]
    for i in range(1, 11):
        star = i <= 2
        sc.append([str(i), ('★ ' if star else '') + 'Service x Summarize Context → TRIAGE', str(3.0 - i * 0.1 + (0.5 if star else 0)), 'Cut cost-to-serve (call)',
                   '42 users × 5 hrs/wk × $60/hr × 48 wks ≈ $605K/yr', '$605K (Est.)'])
    return {
        'Lattice': [['Area', 'Summarize Context', 'Workflow Assist'], ['Service', '★ TRIAGE', ''], ['Finance', '', 'RECONCILE']],
        'Scenarios': sc,
        'Company Profile': [['Field', 'Value'], ['Company', 'Acme']],
        'Source Log': [['#', 'Citation', 'Tier (1/2)']] + [[str(i), f's{i}', '1' if i <= 6 else '2'] for i in range(1, 9)],
    }


class Validator(unittest.TestCase):
    def errs(self, d): return vl.validate(d)[0]

    def test_good_passes(self): self.assertEqual(self.errs(good()), [])

    def test_missing_sheet(self):
        d = good(); del d['Source Log']; self.assertTrue(self.errs(d))

    def test_wrong_arithmetic(self):
        d = good(); d['Scenarios'][3][4] = '42 users × 5 hrs/wk × $60/hr × 48 wks ≈ $905K/yr'
        self.assertTrue(any('multiplies' in e for e in self.errs(d)))

    def test_untagged_dollar(self):
        d = good(); d['Scenarios'][2][5] = '$605K'
        self.assertTrue(any('tagged' in e for e in self.errs(d)))

    def test_star_below_plain(self):
        d = good(); d['Scenarios'][1][1] = 'Service x Summarize Context → TRIAGE'; d['Scenarios'][1][2] = '2.0'
        self.assertTrue(any('star scenario ranks below' in e for e in self.errs(d)))

    def test_score_order(self):
        d = good(); d['Scenarios'][5][2] = '9'
        self.assertTrue(any('descending' in e for e in self.errs(d)))

    def test_star_cell_without_scenario(self):
        d = good(); d['Lattice'].append(['Growth', '★ PROPOSE', ''])
        self.assertTrue(any('Growth' in e for e in self.errs(d)))

    def test_too_few_or_weak_sources(self):
        d = good(); d['Source Log'] = d['Source Log'][:6]; self.assertTrue(any('sources' in e for e in self.errs(d)))
        d = good()
        for r in d['Source Log'][1:]: r[2] = '2'
        self.assertTrue(any('Tier-1 share' in e for e in self.errs(d)))

    def test_scenario_count(self):
        d = good(); d['Scenarios'] = d['Scenarios'][:5]; self.assertTrue(any('10-12' in e for e in self.errs(d)))

    def test_unparseable_basis_only_warns(self):
        d = good(); d['Scenarios'][2][4] = 'see appendix'
        e, w = vl.validate(d); self.assertEqual(e, []); self.assertTrue(w)


if __name__ == '__main__':
    unittest.main()
