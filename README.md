<div align="center">

<img src="assets/flow.svg" alt="harview workflow" width="100%">

# harview

**Turn a browser HAR capture into a privacy-conscious request summary, CSV inventory and portable HTML report.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Dependencies](https://img.shields.io/badge/dependencies-none-16A34A) ![License](https://img.shields.io/badge/license-MIT-8b9cfb)

</div>

## Why it exists

Turn a browser HAR capture into a privacy-conscious request summary, CSV inventory and portable HTML report. It is designed for local workflows: input stays on your machine, and output is easy to inspect or pass to another program.

## Features

- Counts requests, hosts, status classes, response bytes and slow endpoints.
- Exports a standalone HTML report and a flat CSV inventory.
- Omits query strings and never exports authorization or cookie headers.
- Handles malformed HAR files with clear errors.

## Quick start

Python 3.10 or newer. No third-party packages are required.

```bash
python3 main.py capture.har --html report.html --csv requests.csv
```

Run `python3 main.py --help` for the complete command reference.

## Tests

```bash
python3 -m unittest discover -s tests -v
python3 main.py --self-test
```

## Project layout

- `main.py` — command-line application.
- `tests/test_main.py` — regression tests using temporary data.
- `assets/flow.svg` — animated workflow graphic.
- `LICENSE` — MIT.

## Contributing

Include a small reproducible fixture with bug reports. Keep changes focused and run the test suite before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
