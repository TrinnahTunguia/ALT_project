from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATA_PATH = PROJECT_ROOT / "data" / "dataset_cleaned.csv"

class FrequencyRanker:
    def __init__(self):
        df = pd.read_csv(DATA_PATH, encoding="utf-8")
        self.rank_lookup = dict(zip(df["word"], df["zipf_score"]))

    def rank(self, word: str) -> float:
        return self.rank_lookup.get(word, 1.5)
