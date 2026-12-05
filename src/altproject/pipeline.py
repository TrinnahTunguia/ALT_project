from itertools import product

from altproject.core.fst import FilipinoToBaybayinFST, BaybayinToFilipinoFST, TransitionError
from altproject.core.syllable import Syllabifier, SyllableParseError
from altproject.core.tokenizer import Tokenizer, Token, TokenType


class Pipeline:
    def from_filipino(self, sentence: str):
        syllabifier = Syllabifier()
        fst = FilipinoToBaybayinFST()

        tokens: list[Token] = Tokenizer.from_filipino(sentence)

        parts: list[Token, list[str]] = []

        for token in tokens:
            if token.token_type != TokenType.LATIN_FILIPINO:
                parts.append(token)
                continue

            try:
                syllables = syllabifier.from_word(token)
                parts.append(syllables)
            except SyllableParseError:
                # Not parsable
                parts.append(token)

        outputs = []

        for part in parts:
            if type(syllables) != list:
                # Not parsed syllables
                outputs.append(part)
                continue

            try:
                transliterated = fst.from_syllables(part)
                outputs.append(transliterated)
            except TransitionError:
                # Not transliteratable
                outputs.append(part)

        flatten = []

        for output in outputs:
            if type(output) != list:
                flatten.append(str(output))
                continue
            flatten.extend(output)

        return "".join(flatten)

    def from_baybayin(self, sentence: str, top_k: int = 5):
        fst = BaybayinToFilipinoFST()

        tokens: list[Token] = Tokenizer.from_baybayin(sentence)

        candidates = []

        for token in tokens:
            if token.token_type != TokenType.BAYBAYIN_FILIPINO:
                candidates.append({str(token)})
                continue

            try:
                candidate = fst.from_word(token)
                candidates.append(candidate)
            except TransitionError:
                candidates.append({str(token)})

        possible = product(*candidates)

        return list(possible)
