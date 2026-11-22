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
        "r": "ᜇ",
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
            delta[("q0", v_char)] = Transition("q_done", baybayin)

        for c_char, baybayin in self.CONSONANTS.items():
            state = f"q_{c_char}"
            delta[("q0", c_char)] = Transition(state, baybayin)
            delta[("q_done", c_char)] = Transition(state, baybayin)

            for c_char_2, baybayin_2 in self.CONSONANTS.items():
                state_2 = f"q_{c_char_2}"
                delta[(state, c_char_2)] = Transition(state_2, baybayin_2)

            delta[(state, "a")] = Transition("q_done", "")
            delta[(state, "e")] = Transition("q_done", self.KUDLIT_EI)
            delta[(state, "i")] = Transition("q_done", self.KUDLIT_EI)
            delta[(state, "o")] = Transition("q_done", self.KUDLIT_OU)
            delta[(state, "u")] = Transition("q_done", self.KUDLIT_OU)

            delta[(state, self.EOS)] = Transition("q_done", self.VIRAMA)

        delta[("q_done", self.EOS)] = Transition("q_done", "")

        self.machine = MealyMachine(
            initial_state="q0",
            delta=delta,
        )

    def from_syllable(self, syllable: str) -> str:
        self.machine.reset()

        output = ""

        tokenized = Tokenizer.to_grapheme(syllable)

        for i in range(len(tokenized)):
            c = tokenized[i] if i != len(tokenized) else self.EOS
            output += self.machine.step(c)

        return output

    def from_syllables(self, syllables: list[str]) -> list[list[str]]:
        output = []

        for syllable in syllables:
            baybayin = self.from_syllable(syllable)
            output.append(baybayin)

        return output
