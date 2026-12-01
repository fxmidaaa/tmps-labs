# Lab 4 — Behavioral Design Patterns

Moon Watch publishes a bulletin of signals from Jupiter's moons. Publication commands run in order, a format strategy controls the output, and subscribers display or log each publication. The demo reuses the [Bulletin Builder](../lab3/patterns/builder.py) from the structural patterns lab.

## Run the demo

Run these commands from the repository root with Python 3.9 or newer. The application uses the standard library.

```bash
python3 -m lab4.app
```

The default run publishes a full bulletin and then a summary. Both appear in the console and the publication log. Use `--format` to choose the order.

```bash
python3 -m lab4.app --format summary --format full
```

## Project structure

| Location | Contents |
| --- | --- |
| [domain/](domain/) | `MoonWatch` formats bulletins and notifies subscribers. |
| [patterns/](patterns/) | Command, Strategy, and Observer. |
| [app/](app/) | Console demo that wires the patterns together. |
| [tests/](tests/) | Two unit tests for each pattern. |

## Run the tests

```bash
python3 -m unittest discover -s lab4/tests -v
```

See the [report](REPORT.md) for the UML diagrams, code excerpts, and test results.
