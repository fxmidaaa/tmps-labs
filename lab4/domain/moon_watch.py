from lab3.domain.bulletin import Bulletin

from ..patterns.observer import BulletinObserver
from ..patterns.strategy import BulletinFormat


class MoonWatch:
    def __init__(self, formatter: BulletinFormat):
        self._formatter = formatter
        self._observers: list[BulletinObserver] = []

    def set_format(self, formatter: BulletinFormat) -> None:
        self._formatter = formatter

    def subscribe(self, observer: BulletinObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: BulletinObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def publish(self, bulletin: Bulletin) -> None:
        text = self._formatter.format(bulletin)
        for observer in tuple(self._observers):
            observer.update(text)
