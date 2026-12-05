from pathlib import Path
import pandas as pd
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "dataset.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "dataset_cleaned.csv"

def main():
    df = pd.read_csv(DATA_PATH, encoding="cp1252")
    df.columns = ["word", "freq"]

    df["word"] = df["word"].astype(str).str.lower().str.strip()

    df = df[df["word"].str.match(r"^[a-zñ'-]+$")]

    df["rank"] = df.index + 1

    total_tokens = df["freq"].sum()
    df["zipf_score"] = np.log10((df["freq"] / total_tokens) * 1e9).round(2)

    df["percentile"] = df["freq"].rank(pct=True).round(5)
    df.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

if __name__ == "__main__":
    main()
