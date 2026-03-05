# Text File Analyzer

> A powerful CLI tool to analyze text files — count words, lines, and characters, search with regex, compare files with diff, and auto-detect errors, IPs, URLs, and more in logs, code, or documents.

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)]()

---

## Features

- **Word / line / character / sentence counts** — full stats per file
- **Unique word count** and average word/line lengths
- **Top N most frequent words** — with optional stopword filtering
- **Regex pattern search** — find any pattern across files with line numbers
- **Auto-detect mode** — automatically finds errors, warnings, IPs, URLs, emails, and dates
- **Diff comparison** — unified diff between any two text files
- **Multi-file & directory scanning** — analyze entire folders at once
- **Extension filtering** — limit scans to specific file types (e.g. `.log`, `.py`, `.txt`)
- **Export report** — save full analysis to a `.txt` file
- **Zero dependencies** — pure Python standard library

---

## Quick Start

```bash
# Clone the repo
git clone https://github.com/nord342/text-file-analyzer.git
cd text-file-analyzer

# Analyze a file
python text_analyzer.py notes.txt

# Scan a full directory of logs
python text_analyzer.py /var/log/ --ext log --auto-detect

# Compare two files
python text_analyzer.py old.txt new.txt --diff
```

---

## Requirements

- Python **3.10 or higher**
- No third-party packages needed

---

## Usage

```
python text_analyzer.py PATH [PATH ...] [OPTIONS]
```

### Options

| Flag | Description |
|---|---|
| `--top-words N`, `-w N` | Show top N most frequent words (default: 10) |
| `--no-stopwords` | Include common stopwords in word frequency |
| `--no-top-words` | Skip the word frequency section |
| `--regex PATTERN`, `-r PATTERN` | Search for a regex pattern, show matching lines |
| `--case-sensitive` | Make regex search case-sensitive |
| `--auto-detect`, `-a` | Auto-detect errors, warnings, IPs, URLs, emails, dates |
| `--diff` | Unified diff between exactly 2 files |
| `--diff-context N` | Number of context lines for diff (default: 3) |
| `--ext EXT [EXT ...]` | Only scan files with these extensions |
| `--output FILE`, `-o FILE` | Save report to a text file |

---

## Examples

```bash
# Basic stats for a single file
python text_analyzer.py document.txt

# Show top 20 most frequent words
python text_analyzer.py book.txt --top-words 20

# Search for errors and warnings in a log file
python text_analyzer.py server.log --regex "ERROR|WARN"

# Auto-detect IPs, URLs, emails, errors in a log file
python text_analyzer.py access.log --auto-detect

# Diff two versions of a config file
python text_analyzer.py config_old.yaml config_new.yaml --diff

# Analyze all Python files in a project
python text_analyzer.py ./src --ext py

# Analyze all logs and save a report
python text_analyzer.py /var/log/ --ext log --auto-detect --output report.txt

# Find all IP addresses in logs
python text_analyzer.py access.log --regex "\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}"
```

---

## Auto-Detect Categories

When using `--auto-detect`, the tool automatically scans for:

| Category | What it finds |
|---|---|
| `ERRORS` | error, exception, fatal, traceback, critical |
| `WARNINGS` | warn, warning, caution, deprecated |
| `IPS` | IPv4 addresses |
| `URLS` | http:// and https:// links |
| `EMAILS` | Email addresses |
| `DATES` | Common date formats (YYYY-MM-DD, DD/MM/YYYY, etc.) |
| `NUMBERS` | All numeric values |

---

## Sample Output

```
╔══════════════════════════════════════╗
║       Text File Analyzer             ║
╚══════════════════════════════════════╝

────────────────────────────────────────────────────────────
  File   : server.log
  Size   : 142.3 KB
────────────────────────────────────────────────────────────
  Lines            : 3,847  (blank: 12)
  Words            : 28,301  (unique: 1,204)
  Characters       : 198,432  (no spaces: 172,110)
  Sentences        : 3,821
  Avg word length  : 6.01 chars
  Avg line length  : 51.58 chars

  Top words:
      1. request              1,842  ████████████████████
      2. response              934  ██████████
      3. status                710  ████████
      ...

  Auto-detected patterns:
    [ERRORS]  14 unique match(es)
      • Connection refused
      • NullPointerException
    [IPS]  6 unique match(es)
      • 192.168.1.1
      • 10.0.0.42
```

---

## Contributing

Pull requests and issues are welcome! If you find a bug or have a feature idea, please [open an issue](../../issues).

---

## License

MIT © [nord342](https://github.com/nord342)
