import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from examples.capstones.generate_fixtures import generate, write_fixtures


class CapstoneFixtureTests(unittest.TestCase):
    def test_inputs_and_references_are_separate_and_complete(self):
        inputs, labels = generate()
        self.assertEqual(len(inputs), 420)
        self.assertEqual({r['id'] for r in inputs}, {r['id'] for r in labels})
        self.assertEqual(len({r['id'] for r in inputs}), len(inputs))
        self.assertTrue(all('expected' not in row for row in inputs))

    def test_sources_templates_and_exact_inputs_do_not_cross_splits(self):
        inputs, _ = generate()
        for key in ('source_group', 'template_group', 'input'):
            seen = {}
            for row in inputs:
                self.assertEqual(seen.setdefault(row[key], row['split']), row['split'])

    def test_manifests_are_reproducible_and_amounts_balance(self):
        _, labels = generate()
        for row in labels:
            value = row['expected']
            if 'total_cents' in value:
                self.assertEqual(value['subtotal_cents'] + value['tax_cents'], value['total_cents'])
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first, second = write_fixtures(root / 'one'), write_fixtures(root / 'two')
            self.assertEqual(first, second)
            for name, info in first['files'].items():
                content = (root / 'one' / name).read_bytes()
                self.assertEqual(hashlib.sha256(content).hexdigest(), info['sha256'])
                self.assertEqual(len(content.splitlines()), info['rows'])
            self.assertEqual(json.loads((root / 'one' / 'manifest.json').read_text())['counts']['P4'],
                             {'train': 160, 'dev': 40, 'test': 40})
