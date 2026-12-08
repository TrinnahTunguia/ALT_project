from dataclasses import dataclass
from itertools import product
from typing import (
    TYPE_CHECKING,
    ClassVar,
)

if TYPE_CHECKING:
    from altproject.core.tokenizer import Token


class SyllableParseError(Exception):
    def __init__(self, reason: str, word: Token | None = None, idx: int | None = None):
        self.reason = reason
        self.word = word
        self.idx = idx

        message = reason
        if word is not None and idx is not None:
            message = f"Failed to syllabify {word} at index {idx}: {reason}"
        super().__init__(message)

@dataclass(frozen=True)
class Syl:
    onset: list[str]
    nucleus: str
    coda: list[str]

    def as_list(self) -> list[str]:
        return self.onset + [self.nucleus] + self.coda

    def __str__(self):
        return "".join(self.onset) + self.nucleus + "".join(self.coda)

# Token syllabifier
# Clusters are from Magpale, T. (2026). Probabilistic gender indexing in Filipino names: a Maximum Entropy analysis of phonotactic structure. Folia Linguistica. https://doi.org/10.1515/flin-2026-0041
# According to Magpale (2026), onset clusters are of the form {stop/nasal, liquid/slide}

# S -> Word
# Word -> Onset Nucleus Tail
# Onset -> ε | K | Cluster
# Nucleus -> P
# Tail -> CodaOnset2 P Tail | CodaOnset_mn P Tail | CodaOnset P Tail | Onset P Tail | P Tail | Coda | ε
# CodaOnset2 -> K K
# CodaOnset_mn -> K_mn Cluster_r4
# CodaOnset -> K_other K K
# Coda -> K | K K | K K K
# K_stop -> p | b | t | d | k | g | m | n
# K_glide -> y | w | r | l
# Cluster -> K_stop | K_glide
# Cluster_r4 -> bl | br | dr | pl | tr
# P -> a | e | i | o | u
# K -> K_other | K_mn
# K_other -> b | c | d | f | g | h | j | k | l | ng | ñ | p | q | r | s | t | v | w | x | y | z
# K_mn -> m | n
class Syllabifier:
    KATINIG_MN: ClassVar = {
        "m", "n",
    }
    KATINIG_OTHERS: ClassVar = {
        "b", "c", "d", "f", "g", "h", "j", "k", "l", "ng", "ñ", "p", "q", "r", "s", "t", "v", "w", "x", "y", "z",
    }
    PATINIG: ClassVar = {
        "a", "e", "i", "o", "u",
    }
    KATINIG: ClassVar = KATINIG_MN | KATINIG_OTHERS
    K_STOP: ClassVar = {
        "p", "b", "t", "d", "k", "g", "m", "n",
    }
    K_GLIDE: ClassVar = {
        "y", "w", "r", "l",
    }
    CLUSTER: ClassVar = {"".join(c) for c in product(K_STOP, K_GLIDE)}
    CLUSTER_R4: ClassVar = { "bl", "br", "dr", "pl", "tr" }

    def __init__(self):
        self._word = None
        self._idx = -1

    def from_token(self, token: Token) -> list[Syl]:
        self._word = token
        self._idx = -1
        return self._parse_word()

    def from_tokens(self, words: list[Token]) -> list[list[Syl]]:
        return [self.from_token(word) for word in words] 

    # Word -> Onset Nucleus Tail
    def _parse_word(self) -> list[Syl]:
        if not self._word:
            return []

        syllables = []

        onset = self._parse_onset()
        nucleus = self._parse_nucleus()
        self._parse_tail(onset, nucleus, syllables)

        return syllables

    # Onset -> ε | K | Cluster
    def _parse_onset(self) -> str:
        c1 = self._peek(1)
        c2 = self._peek(2)
        self._expect(c1 is not None or c2 is not None, "Expected onset to be not None")

        # Empty
        if self._is_patinig(c1):
            return []
        if self._is_cluster(c1, c2):
            # Assume cluster
            self._next()
            self._next()
            return [c1, c2]
        self._next()
        return [c1]

    # Nucleus -> P
    def _parse_nucleus(self):
        # 1st rule
        c = self._next()
        self._expect(self._is_patinig(c), "Expected nucleus to be patinig")
        return c

    # Tail -> CodaOnset2 P Tail | CodaOnset_mn P Tail | CodaOnset P Tail | Onset P Tail | P Tail | Coda | ε
    def _parse_tail(self, onset: str, nucleus: str, syls: list[Syl]):
        cluster = []

        for i in range(1, len(self._word)):
            c = self._peek(1)
            if not c or self._is_patinig(c):
                break
            cluster.append(self._next())

        # lookahead
        # the number of katinig cluster
        k = len(cluster)

        # Reduplication
        if (len(onset) != 0
                and len(cluster) != 0
                and onset[0] == cluster[0]):
            syls.append(Syl(onset, nucleus, []))
            next_nucleus = self._parse_nucleus()
            self._parse_tail(cluster, next_nucleus, syls)
            return

        # Tail -> Coda | ε
        if self._idx >= (len(self._word) - 1):
            coda = cluster
            syls.append(Syl(onset, nucleus, coda))
            return

        match k:
            case 0: # Tail -> P Tail
                coda, next_onset = [], []
            case 1: # Tail -> Onset P Tail
                coda, next_onset = [], cluster
            case 2: # Tail -> CodaOnset2 P Tail
                coda, next_onset = [cluster[0]], [cluster[1]]
            case 3: # Tail -> CodaOnset_mn P Tail | CodaOnset_other P Tail
                # CodaOnset_mn -> K_mn Cluster_r4
                if cluster[0] in "mn" and cluster[1:] in self.CLUSTER_R4:
                    coda, next_onset = [cluster[0]], cluster[1:]
                # CodaOnset_other -> K
                else:
                    coda, next_onset = cluster[0:2], cluster[2]
            case _:
                self._expect(False, "Expected cluster to be <=3.")

        syls.append(Syl(onset, nucleus, coda))

        next_nucleus = self._parse_nucleus()
        self._parse_tail(next_onset, next_nucleus, syls)

    # -- Helper functions --

    def _peek(self, k=1) -> str | None:
        if (self._idx + k) >= len(self._word):
            return None

        return self._word[self._idx + k]

    def _next(self) -> str | None:
        self._idx += 1

        if self._idx >= len(self._word):
            return None

        return self._word[self._idx]

    def _is_patinig(self, c: str) -> bool:
        return (c in self.PATINIG)

    def _is_katinig(self, c: str) -> bool:
        return (c in self.KATINIG)

    def _is_cluster(self, c1: str, c2: str) -> bool:
        if c1 is None or c2 is None:
            return False

        return ((c1 + c2) in self.CLUSTER)

    def _expect(self, predicate: bool, reason: str):
        if predicate:
            return
        raise SyllableParseError(reason, word = self._word, idx = self._idx)
