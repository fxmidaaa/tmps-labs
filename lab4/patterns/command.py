from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass

from lab3.domain.bulletin import Bulletin

from ..domain.moon_watch import MoonWatch
from .strategy import BulletinFormat


class Command(ABC):
    @abstractmethod
    def execute(self) -> None:
        raise NotImplementedError


@dataclass(frozen=True)
class PublishBulletin(Command):
    watch: MoonWatch
    bulletin: Bulletin

    def execute(self) -> None:
        self.watch.publish(self.bulletin)


@dataclass(frozen=True)
class ChangeFormat(Command):
    watch: MoonWatch
    formatter: BulletinFormat

    def execute(self) -> None:
        self.watch.set_format(self.formatter)


class CommandQueue:
    def __init__(self):
        self._commands: deque[Command] = deque()

    def enqueue(self, command: Command) -> None:
        self._commands.append(command)

    def run(self) -> None:
        while self._commands:
            self._commands.popleft().execute()
