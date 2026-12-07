import csv
import math
import sys
from pathlib import Path

if hasattr(sys, "_MEIPASS"):
    PROJECT_ROOT = Path(sys._MEIPASS)
else:
    PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_PATH = PROJECT_ROOT / "data" / "dataset_cleaned.csv"

class FrequencyRanker:
    def __init__(self):
        with open(DATA_PATH, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            self.rank_lookup = {
                row["word"]: float(row["mean_zipf"])
                for row in reader
            }

    def _score(self, word: str) -> float:
        return self.rank_lookup.get(word, 1.5)

    def _softmax(self, scores: tuple[str, float]) -> dict:
        max_val = max(scores, key=lambda x: x[1])
        exps = [(w, math.exp(x - max_val[1])) for w, x in scores]
        total_exps = sum(exp[1] for exp in exps)
        return [(w, exp / total_exps) for w, exp in exps]

    def _rank_set(self, s: set) -> list:
        scores = [(word, self._score(word)) for word in s]
        probs = self._softmax(scores)
        return sorted(probs, key=lambda x: -x[1])

    def from_sets(self, sets: list[set[str]], top_k=1) -> list[str]:
        ranked = [self._rank_set(s) for s in sets]

        beam = [([], 1.0)]

        for rank in ranked:
            new_beam = []

            for words, prob in beam:
                for word, p in rank:
                    new_beam.append((words + [word], prob * p))

            beam = new_beam[:top_k]

        return sorted(beam, key=lambda x: -x[1])
