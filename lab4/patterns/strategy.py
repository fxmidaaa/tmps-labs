from abc import ABC, abstractmethod

from lab3.domain.bulletin import Bulletin


class BulletinFormat(ABC):
    @abstractmethod
    def format(self, bulletin: Bulletin) -> str:
        raise NotImplementedError


class FullFormat(BulletinFormat):
    def format(self, bulletin: Bulletin) -> str:
        return bulletin.render()


class SummaryFormat(BulletinFormat):
    def format(self, bulletin: Bulletin) -> str:
        return f"{bulletin.title} summary\nEntries: {len(bulletin.entries)}"
