from typing import ClassVar

from altproject.core.fst import (
    BaybayinToFilipinoFST,
    FilipinoToBaybayinFST,
    TransitionError,
)
from altproject.core.ranker import FrequencyRanker
from altproject.core.syllable import Syl, Syllabifier, SyllableParseError
from altproject.core.tokenizer import Token, Tokenizer, TokenType


class Part:
    def __init__(self, part: Token | list[Syl], is_parsable):
        self.part = part
        self.is_parsable = is_parsable

class Pipeline:
    SPECIAL_WORDS: ClassVar[dict[str, str]] = {
        "ng": "nang",
        "mga": "manga",
    }

    def __init__(self):
        self.syllabifier = Syllabifier()
        self.f2b_fst = FilipinoToBaybayinFST()
        self.b2f_fst = BaybayinToFilipinoFST()
        self.ranker = FrequencyRanker()

    def from_filipino(self, sentence: str):
        tokens: list[Token] = Tokenizer.from_filipino(sentence)

        parts: list[Part] = []

        for token in tokens:
            if token.token_type != TokenType.LATIN_FILIPINO:
                parts.append(Part(token, False))
                continue

            word = str(token)
            if word in self.SPECIAL_WORDS:
                token = Token(
                    Tokenizer.to_grapheme(self.SPECIAL_WORDS[word]),
                    TokenType.LATIN_FILIPINO,
                )

            try:
                syllables = self.syllabifier.from_token(token)
                parts.append(Part(syllables, True))
            except SyllableParseError:
                # Not parsable
                parts.append(Part(token, False))

        outputs = []

        for part in parts:
            if not isinstance(part.part, list) and not part.is_parsable:
                # Not parsed syllables
                outputs.append(part.part)
                continue

            try:
                transliterated = self.f2b_fst.from_syllables(part.part)
                outputs.append(transliterated)
            except TransitionError:
                # Not transliteratable
                outputs.append([str(p) for p in part.part])

        flatten = []

        for output in outputs:
            if not isinstance(output, list):
                flatten.append(str(output))
                continue
            flatten.extend(output)

        return "".join(flatten)

    def from_baybayin(self, sentence: str, top_k: int = 5):
        tokens: list[Token] = Tokenizer.from_baybayin(sentence)
        candidates = []

        for token in tokens:
            if token.token_type != TokenType.BAYBAYIN_FILIPINO:
                candidates.append({str(token)})
                continue

            try:
                candidate = self.b2f_fst.from_token(token)
                candidates.append(candidate)
            except TransitionError:
                candidates.append({str(token)})

        ranked = self.ranker.from_sets(candidates, top_k)
        ranked = [("".join(r[0]), r[1]) for r in ranked]

        return ranked
