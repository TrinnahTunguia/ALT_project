from pathlib import Path
import pandas as pd
import numpy as np


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SKETCH_ENGINE_DATA_PATH = PROJECT_ROOT / "data" / "dataset_sketch_engine.csv"
WORTSCHATZ_DATA_PATH = PROJECT_ROOT / "data" / "dataset_wortschatz.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "dataset_cleaned.csv"

def load_rank(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="latin-1")
    df.columns = ["word", "freq"]

    df["word"] = df["word"].astype(str).str.lower().str.strip()

    df = df[df["word"].str.match(r"^[a-zñ]+$")]

    total_tokens = df["freq"].sum()
    df["zipf_score"] = np.log10((df["freq"] / total_tokens) * 1e9).round(2)
    return df

def main():
    df1 = load_rank(SKETCH_ENGINE_DATA_PATH)
    df2 = load_rank(WORTSCHATZ_DATA_PATH)

    df_merged = df1[["word", "zipf_score"]].rename(columns={"zipf_score": "zipf_sketch"}).merge(
        df2[["word", "zipf_score"]].rename(columns={"zipf_score": "zipf_wortschatz"}),
        on="word", how="outer"
    )

    df_merged["mean_zipf"] = df_merged[["zipf_sketch", "zipf_wortschatz"]].mean(axis=1)
    df_merged = df_merged.drop(columns=["zipf_sketch", "zipf_wortschatz"])

    df_merged.to_csv(OUTPUT_PATH, index=False, encoding="utf-8")

if __name__ == "__main__":
    main()
