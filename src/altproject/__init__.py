from altproject.pipeline import Pipeline


def main() -> None:
    pipeline = Pipeline()
    baybayin = pipeline.from_filipino("1, 2, 3, ngayon, kanya kanya na!")
    print(baybayin)
