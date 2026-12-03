from dataclasses import dataclass
from typing import ClassVar

from altproject.core.syllable import Syllabifier
from altproject.core.tokenizer import Tokenizer


class TransitionError(Exception):
    def __init__(self, message: str):
        super().__init__(message)

@dataclass(frozen=True)
class Transition[OutputT]:
    next_state: str
    output: OutputT

class MealyMachine[OutputT]:
    def __init__(self, initial_state: str, delta: dict[tuple[str, str], Transition[OutputT]]):
        self.delta = delta
        self.initial_state = initial_state
        self.state = initial_state

    def reset(self):
        self.state = self.initial_state

    def step(self, move: str) -> OutputT:
        try:
            transition = self.delta[(self.state, move)]
            self.state = transition.next_state
        except KeyError:
            raise TransitionError(f"Could not transition from '{self.state}' on '{move}'")
        return transition.output

class NondeterministicMealyMachine[OutputT]:
    def __init__(self, initial_state: str, delta: dict[tuple[str, str], Transition[OutputT]]):
        self.delta = delta
        self.initial_state = initial_state

    def run(self, inputs: list[str | None]) -> OutputT:
        active = {(self.initial_state, "")}

        for move in inputs:
            nxt = set()
            for state, out in active:
                for t in self.delta.get((state, move), []):
                    nxt.add((t.next_state, out + t.output))
            active = nxt

        return {out for _, out in active}

class SyllableFilToBaybayinFST:
    VOWELS: ClassVar[dict[str, str]] = {"a": "ᜀ", "e": "ᜁ", "i": "ᜁ", "o": "ᜂ", "u": "ᜂ"}
    CONSONANTS: ClassVar[dict[str, str]] = {
        "b": "ᜊ",
        "k": "ᜃ",
        "d": "ᜇ",
        "g": "ᜄ",
        "h": "ᜑ",
        "l": "ᜎ",
        "m": "ᜋ",
        "n": "ᜈ",
        "ng": "ᜅ",
        "p": "ᜉ",
        "r": "\u170D",
        "s": "ᜐ",
        "t": "ᜆ",
        "w": "ᜏ",
        "y": "ᜌ",
    }
    KUDLIT_EI = "\u1712"  # ᜒ
    KUDLIT_OU = "\u1713"  # ᜓ
    VIRAMA = "\u1714"     # ᜔

    EOS = None # End of Syllable

    def __init__(self):
        delta: dict[tuple[str, str], Transition[str]] = {}

        for v_char, baybayin in self.VOWELS.items():
            delta[("q0", v_char)] = Transition("q_nucleus", baybayin)

        for c_char, baybayin in self.CONSONANTS.items():
            state = f"q_onset_{c_char}"
            delta[("q0", c_char)] = Transition(state, baybayin)

            # cluster
            for c_char_2, baybayin_2 in self.CONSONANTS.items():
                state_2 = f"q_onset_{c_char_2}"
                delta[(state, c_char_2)] = Transition(state_2, baybayin_2)

            # onset + vowel
            delta[(state, "a")] = Transition("q_nucleus", "")
            delta[(state, "e")] = Transition("q_nucleus", self.KUDLIT_EI)
            delta[(state, "i")] = Transition("q_nucleus", self.KUDLIT_EI)
            delta[(state, "o")] = Transition("q_nucleus", self.KUDLIT_OU)
            delta[(state, "u")] = Transition("q_nucleus", self.KUDLIT_OU)

            delta[(state, self.EOS)] = Transition("q_done", self.VIRAMA)

        # coda
        for c_char, baybayin in self.CONSONANTS.items():
            state_coda = f"q_coda_{c_char}"
            delta[("q_nucleus", c_char)] = Transition(f"q_coda_{c_char}", baybayin)
            delta[(f"q_coda_{c_char}", self.EOS)] = Transition("q_done", self.VIRAMA)

            # coda cluster

            for c_char_2, baybayin_2 in self.CONSONANTS.items():
                state_coda2 = f"q_coda_{c_char_2}"
                delta[(state_coda, c_char_2)] = Transition(state_coda2, baybayin_2)
                delta[(state_coda2, self.EOS)] = Transition("q_done", self.VIRAMA)

        delta[("q_done", self.EOS)] = Transition("q_done", "")
        delta[("q_nucleus", self.EOS)] = Transition("q_done", "")

        self.machine = MealyMachine(
            initial_state="q0",
            delta=delta,
        )

    def from_syllable(self, syllable: str) -> str:
        self.machine.reset()

        output = ""

        tokenized = Tokenizer.to_grapheme(syllable)

        for i in range(len(tokenized) + 1):
            c = tokenized[i] if i != len(tokenized) else self.EOS
            output += self.machine.step(c)

        return output

    def from_syllables(self, syllables: list[str]) -> list[list[str]]:
        output = []

        for syllable in syllables:
            baybayin = self.from_syllable(syllable)
            output.append(baybayin)

        return output

class BaybayinToFilipinoFST:
    VOWELS: ClassVar[dict[str, str]] = {"ᜀ": "a", "ᜁ": ["e", "i"], "ᜂ": ["o", "u"]}
    CONSONANTS: ClassVar[dict[str, str]] = {
        "ᜊ": "b",
        "ᜃ": "k",
        "ᜇ": "d",
        "ᜄ": "g",
        "ᜑ": "h",
        "ᜎ": "l",
        "ᜋ": "m",
        "ᜈ": "n",
        "ᜅ": "ng",
        "ᜉ": "p",
        "\u170D": "r",
        "ᜐ": "s",
        "ᜆ": "t",
        "ᜏ": "w",
        "ᜌ": "y",
    }

    KUDLIT_EI = "\u1712"  # ᜒ
    KUDLIT_OU = "\u1713"  # ᜓ
    VIRAMA = "\u1714"     # ᜔
    def __init__(self):
        delta: dict[tuple[str, str], Transition[str]] = {}

        for baybayin, vowel in self.VOWELS.items():
            delta[("q0", baybayin)] = [
                Transition("q0", v) for v in vowel
            ]

        for baybayin, consonant in self.CONSONANTS.items():
            state = f"q_{consonant}"
            delta[("q0", baybayin)] = [
                Transition(state, consonant),
            ]

            for baybayin2, consonant2 in self.CONSONANTS.items():
                state2 = f"q_{consonant2}"
                delta[(state, baybayin2)] = [Transition(state2, "a" + consonant2)]
            for baybayin2, vowel in self.VOWELS.items():
                state2 = f"q_{"".join(vowel)}"
                delta[(state, baybayin2)] = [Transition(state2, "a" + v) for v in vowel]

            delta[(state, self.KUDLIT_EI)] = [
                Transition("q0", "e"),
                Transition("q0", "i"),
            ]
            delta[(state, self.KUDLIT_OU)] = [
                Transition("q0", "o"),
                Transition("q0", "u"),
            ]
            delta[(state, self.VIRAMA)] = [
                Transition("q0", ""),
            ]

        self.machine = NondeterministicMealyMachine(
            initial_state="q0",
            delta=delta,
        )

    def from_sentence(self, sentence: str) -> list[str]:
        words = sentence.split(" ")

        candidates = []

        for word in words:
            candidate = self.machine.run(word)
            candidates.append(candidate)

        return candidates

test = Tokenizer.from_filipino("ang mga tao ay lumilipad")
baybayin = []

for tok in test:
    syllabified = Syllabifier().syllabify_word(tok)

    baybayin.append("".join(SyllableFilToBaybayinFST().from_syllables(syllabified)))

baybayin = " ".join(baybayin)

print(baybayin)
print(BaybayinToFilipinoFST().from_sentence(baybayin))
