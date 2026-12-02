"""Colour volumes must stay registered inside a single printable cap."""
import unittest
from collections import Counter
from pathlib import Path
from working_3mf import ROOT, COLOURS, band_parts
import catalogue

class PrintProjectTests(unittest.TestCase):
    def test_every_cap_retains_its_registered_source_colours(self):
        caps = [(folder, part) for folder, part in catalogue.records() if part.get('colour_bands')]
        self.assertEqual(len(caps), 36)
        for folder, part in caps:
            with self.subTest(part=folder.name):
                components = band_parts(folder/'3dpr_banded.3mf')
                self.assertTrue(all(mesh.is_volume for _, mesh, _ in components))
                actual = {COLOURS[slot-1] for _, _, slot in components}
                expected = {'#00B1B7', '#000000'} | {band['hex'].upper() for band in part['colour_bands']}
                self.assertEqual(actual, expected)
                self.assertEqual(sum(name == 'Black face marking' for name,_,_ in components), 1)
