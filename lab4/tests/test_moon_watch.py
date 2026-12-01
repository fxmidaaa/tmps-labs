import unittest

from lab3.domain.bulletin import SignalEntry
from lab3.patterns.builder import BulletinBuilder
from lab4.domain.moon_watch import MoonWatch
from lab4.patterns.command import ChangeFormat, CommandQueue, PublishBulletin
from lab4.patterns.observer import ConsoleObserver, PublicationLog
from lab4.patterns.strategy import FullFormat, SummaryFormat


FULL_TEXT = "Moon Watch\nIo: Volcano awakened\nReport complete"
SUMMARY_TEXT = "Moon Watch summary\nEntries: 1"


def make_bulletin():
    return (
        BulletinBuilder()
        .set_title("Moon Watch")
        .add_entry(SignalEntry("Io", "Volcano awakened"))
        .set_footer("Report complete")
        .build()
    )


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.bulletin = make_bulletin()
        self.watch = MoonWatch(FullFormat())
        self.log = PublicationLog()
        self.watch.subscribe(self.log)
        self.queue = CommandQueue()

    def test_publish_waits_in_queue(self):
        self.queue.enqueue(PublishBulletin(self.watch, self.bulletin))
        self.assertEqual(self.log.publications, ())

        self.queue.run()
        self.assertEqual(self.log.publications, (FULL_TEXT,))

    def test_queue_preserves_order_and_drains(self):
        self.queue.enqueue(PublishBulletin(self.watch, self.bulletin))
        self.queue.enqueue(ChangeFormat(self.watch, SummaryFormat()))
        self.queue.enqueue(PublishBulletin(self.watch, self.bulletin))

        self.queue.run()
        self.queue.run()
        self.assertEqual(self.log.publications, (FULL_TEXT, SUMMARY_TEXT))


class StrategyTests(unittest.TestCase):
    def test_full_format_renders_signal_and_footer(self):
        self.assertEqual(FullFormat().format(make_bulletin()), FULL_TEXT)

    def test_summary_format_can_replace_full_format(self):
        bulletin = make_bulletin()
        watch = MoonWatch(FullFormat())
        log = PublicationLog()
        watch.subscribe(log)

        watch.publish(bulletin)
        watch.set_format(SummaryFormat())
        watch.publish(bulletin)

        self.assertEqual(log.publications, (FULL_TEXT, SUMMARY_TEXT))


class ObserverTests(unittest.TestCase):
    def setUp(self):
        self.bulletin = make_bulletin()
        self.watch = MoonWatch(FullFormat())
        self.output = []
        self.console = ConsoleObserver(self.output.append)
        self.log = PublicationLog()
        self.watch.subscribe(self.console)
        self.watch.subscribe(self.log)

    def test_both_subscribers_receive_the_publication(self):
        self.watch.publish(self.bulletin)

        self.assertEqual(self.output, [FULL_TEXT])
        self.assertEqual(self.log.publications, (FULL_TEXT,))

    def test_unsubscribing_stops_future_notifications(self):
        self.watch.publish(self.bulletin)
        self.watch.unsubscribe(self.console)
        self.watch.publish(self.bulletin)

        self.assertEqual(self.output, [FULL_TEXT])
        self.assertEqual(self.log.publications, (FULL_TEXT, FULL_TEXT))
