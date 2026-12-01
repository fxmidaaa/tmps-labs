from argparse import ArgumentParser

from lab3.domain.bulletin import SignalEntry
from lab3.patterns.builder import BulletinBuilder

from ..domain.moon_watch import MoonWatch
from ..patterns.command import ChangeFormat, CommandQueue, PublishBulletin
from ..patterns.observer import ConsoleObserver, PublicationLog
from ..patterns.strategy import FullFormat, SummaryFormat


def main() -> None:
    formatters = {"full": FullFormat, "summary": SummaryFormat}
    parser = ArgumentParser(description="Publish sample Moon Watch bulletins.")
    parser.add_argument(
        "--format",
        action="append",
        choices=formatters,
        help="Publication format. Repeat to publish in more than one format.",
    )
    args = parser.parse_args()
    first_format, *remaining_formats = args.format or ["full", "summary"]

    bulletin = (
        BulletinBuilder()
        .set_title("Moon Watch")
        .add_entry(SignalEntry("Io", "Volcano awakened"))
        .add_entry(SignalEntry("Europa", "Ocean discovered"))
        .set_footer("Report complete")
        .build()
    )

    watch = MoonWatch(formatters[first_format]())
    log = PublicationLog()
    watch.subscribe(ConsoleObserver())
    watch.subscribe(log)

    queue = CommandQueue()
    queue.enqueue(PublishBulletin(watch, bulletin))
    for name in remaining_formats:
        queue.enqueue(ChangeFormat(watch, formatters[name]()))
        queue.enqueue(PublishBulletin(watch, bulletin))
    queue.run()

    print(f"Publications logged: {len(log.publications)}")


if __name__ == "__main__":
    main()
