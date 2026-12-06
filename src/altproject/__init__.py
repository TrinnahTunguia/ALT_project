from altproject.pipeline import Pipeline


def main() -> None:
    pipeline = Pipeline()
    user = input(" > ")
    baybayin = pipeline.from_filipino(user)
    filipino = pipeline.from_baybayin(baybayin, top_k=10)
    print(baybayin)

    for (f, prob) in filipino:
        print(f, prob)
