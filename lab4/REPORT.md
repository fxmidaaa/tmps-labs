# Lab 4 — Behavioral Design Patterns | Cimendur Rustem, FAF-243

## Domain description

Moon Watch publishes bulletins about signals from Jupiter's moons. The console client builds one bulletin with the Builder from the structural patterns lab, then queues publications in the requested formats. When a publish command runs, Moon Watch formats the bulletin and sends the result to its console and log subscribers. [Console demo](app/__main__.py) · [Bulletin Builder](../lab3/patterns/builder.py)

## 1. Command

The client can prepare a batch of publications and format changes. `Command` defines the operation the invoker can run. `PublishBulletin` and `ChangeFormat` are concrete commands, `CommandQueue` is the invoker, and `MoonWatch` is the receiver. A new `Command` subclass can use the same queue.

```mermaid
classDiagram
    class Command {
        <<abstract>>
        +execute()
    }
    class PublishBulletin {
        +execute()
    }
    class ChangeFormat {
        +execute()
    }
    class CommandQueue {
        +enqueue(command)
        +run()
    }
    class MoonWatch {
        +publish(bulletin)
        +set_format(formatter)
    }
    Command <|-- PublishBulletin
    Command <|-- ChangeFormat
    CommandQueue --> Command : queues and executes
    PublishBulletin --> MoonWatch : publishes through
    ChangeFormat --> MoonWatch : changes format on
```

### Code excerpt

```python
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
```

Each command holds the receiver and its arguments. The queue runs commands in insertion order through `execute()`, so a format change takes effect at its position in the batch. [Command source](patterns/command.py)

### Unit tests

| Test | What it checks |
| --- | --- |
| `test_publish_waits_in_queue` | A queued publication reaches the log when the queue runs. |
| `test_queue_preserves_order_and_drains` | The format changes between two publications, and a second call to `run()` leaves the log at two entries. |

[Test source](tests/test_moon_watch.py) · [Passing test log](#test-run)

## 2. Strategy

Editors can choose between the full bulletin and a summary with the entry count. `MoonWatch` is the context, `BulletinFormat` is the strategy interface, and `FullFormat` and `SummaryFormat` implement it. The client can pass any `BulletinFormat` subclass when it creates `MoonWatch` or when it queues a format change.

```mermaid
classDiagram
    class MoonWatch {
        +set_format(formatter)
        +publish(bulletin)
    }
    class BulletinFormat {
        <<abstract>>
        +format(bulletin) str
    }
    class FullFormat {
        +format(bulletin) str
    }
    class SummaryFormat {
        +format(bulletin) str
    }
    MoonWatch --> BulletinFormat : delegates formatting
    BulletinFormat <|-- FullFormat
    BulletinFormat <|-- SummaryFormat
```

### Code excerpt

```python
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
```

Both strategies accept the same immutable bulletin. `MoonWatch.publish()` calls the current strategy's `format()` method, so queued format changes take effect during the same run. [Strategy source](patterns/strategy.py) · [Context source](domain/moon_watch.py)

### Unit tests

| Test | What it checks |
| --- | --- |
| `test_full_format_renders_signal_and_footer` | The full format includes the title, signal, and footer. |
| `test_summary_format_can_replace_full_format` | Changing the strategy on a running `MoonWatch` instance produces the expected summary for the same bulletin. |

[Test source](tests/test_moon_watch.py) · [Passing test log](#test-run)

## 3. Observer

The console and publication log react to each completed publication. `MoonWatch` is the subject, `BulletinObserver` defines the notification method, and `ConsoleObserver` and `PublicationLog` are concrete observers. New observers can subscribe through the same interface while the program runs.

```mermaid
classDiagram
    class MoonWatch {
        +subscribe(observer)
        +unsubscribe(observer)
        +publish(bulletin)
    }
    class BulletinObserver {
        <<abstract>>
        +update(text)
    }
    class ConsoleObserver {
        +update(text)
    }
    class PublicationLog {
        +publications
        +update(text)
    }
    MoonWatch "1" --> "0..*" BulletinObserver : notifies
    BulletinObserver <|-- ConsoleObserver
    BulletinObserver <|-- PublicationLog
```

### Code excerpt

```python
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
```

The subject formats each publication once and calls `update()` on every current subscriber. Removing a subscriber changes who receives the next publication. [Subject source](domain/moon_watch.py) · [Observer source](patterns/observer.py)

### Unit tests

| Test | What it checks |
| --- | --- |
| `test_both_subscribers_receive_the_publication` | Both the console and the log receive the formatted text. |
| `test_unsubscribing_stops_future_notifications` | After the console unsubscribes, the log still receives the next publication. |

[Test source](tests/test_moon_watch.py) · [Passing test log](#test-run)

## Test run

```text
$ python3 -m unittest discover -s lab4/tests -v
+test_publish_waits_in_queue (test_moon_watch.CommandTests.test_publish_waits_in_queue) ... ok
test_queue_preserves_order_and_drains (test_moon_watch.CommandTests.test_queue_preserves_order_and_drains) ... ok
test_both_subscribers_receive_the_publication (test_moon_watch.ObserverTests.test_both_subscribers_receive_the_publication) ... ok
test_unsubscribing_stops_future_notifications (test_moon_watch.ObserverTests.test_unsubscribing_stops_future_notifications) ... ok
test_full_format_renders_signal_and_footer (test_moon_watch.StrategyTests.test_full_format_renders_signal_and_footer) ... ok
test_summary_format_can_replace_full_format (test_moon_watch.StrategyTests.test_summary_format_can_replace_full_format) ... ok

----------------------------------------------------------------------
Ran 6 tests in 0.000s

OK
```

## Conclusions

The part that needed the most care was when the format takes effect. A publish command reads the current strategy when it runs, so a queued format change affects the following publications. If editors needed to move individual publication jobs between queues, I would give each job its own format so it carries all the settings it needs.
