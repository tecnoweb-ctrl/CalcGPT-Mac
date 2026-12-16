"""Bounded conversation context held only in the running Mac process."""
from collections import deque

from .protocol import display_text


class ChatMemory:
    def __init__(self, backend, max_turns=6):
        if not 0 <= max_turns <= 12:
            raise ValueError("History must contain 0-12 exchanges.")
        self.backend = backend
        self.turns = deque(maxlen=max_turns)

    def answer(self, question):
        if " ".join(question.upper().split()) in {"NEW CHAT", "RESET CONTEXT"}:
            self.turns.clear()
            return "New chat. Context cleared."
        messages = []
        for question_before, answer_before in self.turns:
            messages.extend([
                {"role": "user", "content": question_before},
                {"role": "assistant", "content": answer_before},
            ])
        messages.append({"role": "user", "content": question})
        raw = self.backend(messages)
        if not isinstance(raw, str) or not raw.strip():
            raise RuntimeError("No text returned. Try again.")
        response = display_text(raw)
        self.turns.append((question, response))
        return response
