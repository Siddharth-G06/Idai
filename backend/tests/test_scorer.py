import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import scorer


class ScorerTests(unittest.TestCase):
    def run_scorer(self, datasets):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        data_dir = Path(temp_dir.name)

        for name, promises in datasets.items():
            (data_dir / f"{name}_promises.json").write_text(
                json.dumps(promises), encoding="utf-8"
            )

        output_path = data_dir / "scores.json"
        metadata_path = data_dir / "metadata.json"
        with (
            patch.object(scorer, "DATA_DIR", data_dir),
            patch.object(scorer, "OUTPUT", output_path),
            patch.object(scorer, "META_OUT", metadata_path),
        ):
            scorer.run()

        return json.loads(output_path.read_text(encoding="utf-8"))

    def test_status_credit_depends_on_ruling_or_opposition_context(self):
        scores = self.run_scorer(
            {
                "dmk_2021": [
                    {"status": "fulfilled"},
                    {"status": "fulfilled_by_other"},
                    {"status": "pending"},
                    {"status": "unfulfilled"},
                ],
                "dmk_2016": [
                    {"status": "fulfilled"},
                    {"status": "fulfilled_by_other"},
                    {"status": "pending"},
                    {"status": "unfulfilled"},
                ],
            }
        )

        self.assertEqual(scores["DMK 2021"]["fulfilled"], 1.9)
        self.assertEqual(scores["DMK 2021"]["score"], 47.5)
        self.assertEqual(scores["DMK 2016"]["fulfilled"], 2.0)
        self.assertEqual(scores["DMK 2016"]["score"], 50.0)

    def test_empty_promises_produce_zero_score_and_confidence(self):
        scores = self.run_scorer({"dmk_2021": []})

        self.assertEqual(scores["DMK 2021"]["total"], 0)
        self.assertEqual(scores["DMK 2021"]["score"], 0.0)
        self.assertEqual(scores["DMK 2021"]["avg_llm_confidence"], 0.0)


if __name__ == "__main__":
    unittest.main()
