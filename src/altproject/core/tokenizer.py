import re
from enum import Enum, auto

from altproject.core.syllable import Syllabifier


class TokenType(Enum):
    LATIN_FILIPINO       = auto()
    LATIN_NONFILIPINO    = auto()
    BAYBAYIN_FILIPINO    = auto()
    BAYBAYIN_NONFILIPINO = auto()
    WHITESPACE           = auto()

class Token:
    def __init__(self, graphemes: list[str], token_type: TokenType):
        self.graphemes = graphemes
        self.token_type = token_type

    def __repr__(self):
        return f"(\"{self!s}\", {self.token_type!s})"

    def __str__(self):
        return "".join(self.graphemes)

    def __iter__(self):
        yield from self.graphemes

    def __len__(self):
        return len(self.graphemes)

    def __getitem__(self, idx):
        return self.graphemes[idx]

class Tokenizer:
    @staticmethod
    def from_filipino(source: str) -> list[Token]:
        fil = source.strip().lower()
        pieces = re.split(r"(\s+)", fil)
        tokens: list[Token] = []

        is_valid_filipino = lambda x: (x in (Syllabifier.KATINIG | Syllabifier.PATINIG))

        for piece in pieces:
            if piece.isspace():
                tokens.append(Token(piece, TokenType.WHITESPACE))
                continue

            grapheme = Tokenizer.to_grapheme(piece)
            current = []
            i = 0
            valid = is_valid_filipino(grapheme[0])

            while i < len(grapheme):
                g = grapheme[i]

                valid_new = is_valid_filipino(g)

                if valid != valid_new:
                    tokens.append(Token(current, TokenType.LATIN_FILIPINO if valid else TokenType.LATIN_NONFILIPINO))
                    valid = valid_new
                    current = []
                    continue

                current.append(g)
                i += 1

            if current:
                tokens.append(Token(current, TokenType.LATIN_FILIPINO if valid else TokenType.LATIN_NONFILIPINO))

        return tokens

    @staticmethod
    def from_baybayin(source: str) -> list[Token]:
        pieces = re.split(r"(\s+)", source)
        tokens: list[Token] = []

        is_baybayin = lambda x: (len(x) != 1 and (0x1700 <= ord(x) <= 0x171F))

        for piece in pieces:
            if piece.isspace():
                tokens.append(Token(piece, TokenType.WHITESPACE))
                continue

            grapheme = piece
            current = []
            i = 0
            valid = is_baybayin(grapheme[0])

            while i < len(grapheme):
                g = grapheme[i]

                valid_new = is_baybayin(g)

                if valid != valid_new:
                    tokens.append(Token(current, TokenType.BAYBAYIN_FILIPINO if valid else TokenType.BAYBAYIN_NONFILIPINO))
                    valid = valid_new
                    current = []
                    continue

                current.append(g)
                i += 1

            if current:
                tokens.append(Token(current, TokenType.BAYBAYIN_FILIPINO if valid else TokenType.BAYBAYIN_NONFILIPINO))

        return tokens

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
