import tempfile
import unittest
from pathlib import Path

from ripplelab.study import run_study, write_study


class StudyTests(unittest.TestCase):
    def test_study_is_reproducible(self):
        first = run_study(users=90, communities=6, repetitions=4, seed=2026)
        second = run_study(users=90, communities=6, repetitions=4, seed=2026)
        self.assertEqual(first, second)
        self.assertEqual(set(first["designs"]), {"individual", "community"})

    def test_study_writer_creates_a_machine_readable_report(self):
        result = run_study(users=90, communities=6, repetitions=3, seed=10)
        with tempfile.TemporaryDirectory() as folder:
            write_study(result, Path(folder))
            self.assertTrue((Path(folder) / "summary.json").exists())
            self.assertTrue((Path(folder) / "replications.csv").exists())


if __name__ == "__main__":
    unittest.main()
