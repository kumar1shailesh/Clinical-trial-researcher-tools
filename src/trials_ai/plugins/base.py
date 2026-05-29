from __future__ import annotations

from abc import ABC, abstractmethod

from trials_ai.models import AdverseEvent, Citation, Subject, Trial, Visit


class LLMPlugin(ABC):
    name: str = "base_llm"

    @abstractmethod
    def generate(self, prompt: str, system: str | None = None) -> str: ...


class RegistrySearchPlugin(ABC):
    """Search a clinical-trials registry by free-text query."""

    name: str = "base_registry"

    @abstractmethod
    def search(self, query: str, *, status: str | None = None,
               limit: int = 10) -> list[Trial]: ...


class EDCPlugin(ABC):
    """Pluggable electronic data capture source.

    Concrete plugins return synthetic / de-identified subjects, visits, and
    adverse events for the bundled demo. A production deployment writes a
    plugin that talks to your real EDC's REST or ODM-XML export."""

    name: str = "base_edc"

    @abstractmethod
    def subjects(self) -> list[Subject]: ...

    @abstractmethod
    def visits(self) -> list[Visit]: ...

    @abstractmethod
    def adverse_events(self) -> list[AdverseEvent]: ...


class CitationPlugin(ABC):
    name: str = "base_citation"

    @abstractmethod
    def search(self, question: str, top_k: int = 5) -> list[Citation]: ...


class DeidentifyPlugin(ABC):
    """Removes / replaces identifiers per a Safe Harbor-style policy."""

    name: str = "base_deid"

    @abstractmethod
    def redact_text(self, text: str) -> str: ...


class NotificationPlugin(ABC):
    name: str = "base_notify"

    @abstractmethod
    def send(self, *, subject: str, body: str, **meta) -> bool: ...
