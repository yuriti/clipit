"""A prompt that knows where its static part ends, so that a server can cache that part (docs/dev/prompt-cache.md)."""
from __future__ import annotations


class Prompt(str):
    """The whole prompt as a plain string, plus `cache_until`: the length of the static start, the same in every call
    of the agent. Text appended with `+` (a repair note) keeps it; any other change gives a plain `str` without it."""

    cache_until: int

    def __new__(cls, static: str, data: str) -> Prompt:
        self = super().__new__(cls, static + data)
        self.cache_until = len(static)
        return self

    def __add__(self, more: str) -> Prompt:
        return Prompt(self[:self.cache_until], self[self.cache_until:] + more)
