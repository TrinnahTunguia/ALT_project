
class Tokenizer:
    @staticmethod
    def from_filipino(source: str) -> list[str]:
        return source.strip().lower().split(" ")

    @staticmethod
    def to_grapheme(word: str) -> list[str]:
        graphemes = []
        i = 0
        n = len(word)
        while i < n:
            if i + 1 < n and word[i] == "n" and word[i + 1] == "g":
                graphemes.append("ng")
                i += 2
                continue
            graphemes.append(word[i])
            i += 1
        return graphemes

