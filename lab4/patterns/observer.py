from abc import ABC, abstractmethod
from collections.abc import Callable


class BulletinObserver(ABC):
    @abstractmethod
    def update(self, text: str) -> None:
        raise NotImplementedError


class ConsoleObserver(BulletinObserver):
    def __init__(self, output: Callable[[str], None] = print):
        self._output = output

    def update(self, text: str) -> None:
        self._output(text)


class PublicationLog(BulletinObserver):
    def __init__(self):
        self._publications: list[str] = []

    @property
    def publications(self) -> tuple[str, ...]:
        return tuple(self._publications)

    def update(self, text: str) -> None:
        self._publications.append(text)
