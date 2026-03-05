#!/usr/bin/env python3
"""
text_analyzer.py — Analyze text files: stats, patterns, diffs, and summaries.

Usage:
    python text_analyzer.py file.txt
    python text_analyzer.py file.txt --top-words 20
    python text_analyzer.py file.txt --regex "ERROR|WARN"
    python text_analyzer.py file1.txt file2.txt --diff
    python text_analyzer.py logs/ --ext log --regex "\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}"
    python text_analyzer.py file.txt --output report.txt

Author: https://github.com/nord342
License: MIT
"""

import os
import re
import sys
import argparse
import difflib
from pathlib import Path
from collections import Counter


# ─────────────────────────────────────────────
#  Reading
# ─────────────────────────────────────────────

def read_file(path: Path) -> str | None:
    """Read a text file, trying utf-8 then latin-1 as fallback."""
    for encoding in ("utf-8", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except (UnicodeDecodeError, OSError):
            continue
    print(f"  [WARN] Cannot read {path} — skipping.")
    return None


def collect_files(paths: list[str], extensions: list[str] | None) -> list[Path]:
    """Expand paths to a flat list of files, applying optional extension filter."""
    ext_filter = {e.lower().lstrip(".") for e in extensions} if extensions else None
    files: list[Path] = []

    for p in paths:
        path = Path(p).expanduser().resolve()
        if path.is_file():
            files.append(path)
        elif path.is_dir():
            for f in sorted(path.rglob("*")):
                if f.is_file():
                    if ext_filter is None or f.suffix.lower().lstrip(".") in ext_filter:
                        files.append(f)
        else:
            print(f"  [WARN] Path not found: {path}")

    return files


# ─────────────────────────────────────────────
#  Stats
# ─────────────────────────────────────────────

def count_stats(text: str) -> dict:
    """Return basic statistics for a block of text."""
    lines = text.splitlines()
    words = re.findall(r"\b\w+\b", text)
    chars_no_space = re.sub(r"\s", "", text)
    sentences = re.split(r"[.!?]+", text)
    sentences = [s.strip() for s in sentences if s.strip()]
    blank_lines = sum(1 for line in lines if line.strip() == "")
    avg_word_len = (sum(len(w) for w in words) / len(words)) if words else 0
    avg_line_len = (sum(len(l) for l in lines) / len(lines)) if lines else 0

    return {
        "lines": len(lines),
        "blank_lines": blank_lines,
        "words": len(words),
        "characters": len(text),
        "characters_no_spaces": len(chars_no_space),
        "sentences": len(sentences),
        "avg_word_length": round(avg_word_len, 2),
        "avg_line_length": round(avg_line_len, 2),
        "unique_words": len(set(w.lower() for w in words)),
    }


def top_words(text: str, n: int = 10, exclude_common: bool = True) -> list[tuple[str, int]]:
    """Return the N most frequent words."""
    stopwords = {
        "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
        "of", "with", "is", "it", "this", "that", "was", "are", "be", "as",
        "by", "from", "not", "have", "has", "had", "he", "she", "they", "we",
        "you", "i", "its", "if", "so", "do", "did", "will", "can", "been",
        "their", "there", "then", "than", "when", "what", "which", "who",
    }
    words = [w.lower() for w in re.findall(r"\b[a-zA-Z]{2,}\b", text)]
    if exclude_common:
        words = [w for w in words if w not in stopwords]
    return Counter(words).most_common(n)


# ─────────────────────────────────────────────
#  Pattern / Regex search
# ─────────────────────────────────────────────

BUILTIN_PATTERNS = {
    "errors":    r"\b(error|exception|fatal|traceback|critical)\b",
    "warnings":  r"\b(warn|warning|caution|deprecated)\b",
    "ips":       r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b",
    "urls":      r"https?://[^\s\"'<>]+",
    "emails":    r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
    "dates":     r"\b\d{4}[-/]\d{2}[-/]\d{2}\b|\b\d{2}[-/]\d{2}[-/]\d{4}\b",
    "numbers":   r"\b\d+(?:\.\d+)?\b",
}


def search_pattern(text: str, pattern: str,
                   case_sensitive: bool = False) -> list[tuple[int, str, list[str]]]:
    """
    Search for a regex pattern in text.
    Returns list of (line_number, line_text, matches).
    """
    flags = 0 if case_sensitive else re.IGNORECASE
    results = []
    for i, line in enumerate(text.splitlines(), 1):
        matches = re.findall(pattern, line, flags)
        if matches:
            results.append((i, line.rstrip(), matches))
    return results


def auto_detect(text: str) -> dict[str, list]:
    """Run all built-in patterns and return matches by category."""
    found = {}
    for name, pattern in BUILTIN_PATTERNS.items():
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            found[name] = list(dict.fromkeys(matches))  # deduplicate, preserve order
    return found


# ─────────────────────────────────────────────
#  Diff
# ─────────────────────────────────────────────

def compare_files(path_a: Path, path_b: Path,
                  context: int = 3, unified: bool = True) -> str:
    """Return a unified or context diff between two files."""
    text_a = read_file(path_a)
    text_b = read_file(path_b)

    if text_a is None or text_b is None:
        return "[ERROR] Could not read one or both files for comparison."

    lines_a = text_a.splitlines(keepends=True)
    lines_b = text_b.splitlines(keepends=True)

    if unified:
        diff = difflib.unified_diff(
            lines_a, lines_b,
            fromfile=str(path_a), tofile=str(path_b),
            n=context,
        )
    else:
        diff = difflib.context_diff(
            lines_a, lines_b,
            fromfile=str(path_a), tofile=str(path_b),
            n=context,
        )

    result = "".join(diff)
    return result if result else "Files are identical."


# ─────────────────────────────────────────────
#  Printing helpers
# ─────────────────────────────────────────────

def human_size(num_bytes: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if abs(num_bytes) < 1024.0:
            return f"{num_bytes:.1f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.1f} TB"


def print_stats(path: Path, stats: dict, size: int) -> None:
    print(f"\n{'─' * 60}")
    print(f"  File   : {path}")
    print(f"  Size   : {human_size(size)}")
    print(f"{'─' * 60}")
    print(f"  Lines            : {stats['lines']:,}  (blank: {stats['blank_lines']:,})")
    print(f"  Words            : {stats['words']:,}  (unique: {stats['unique_words']:,})")
    print(f"  Characters       : {stats['characters']:,}  (no spaces: {stats['characters_no_spaces']:,})")
    print(f"  Sentences        : {stats['sentences']:,}")
    print(f"  Avg word length  : {stats['avg_word_length']} chars")
    print(f"  Avg line length  : {stats['avg_line_length']} chars")


def print_top_words(words: list[tuple[str, int]]) -> None:
    print("\n  Top words:")
    for i, (word, count) in enumerate(words, 1):
        bar = "█" * min(count, 40)
        print(f"    {i:>3}. {word:<20} {count:>6}  {bar}")


def print_pattern_results(results: list[tuple[int, str, list[str]]], pattern: str) -> None:
    if not results:
        print(f"\n  No matches found for pattern: {pattern!r}")
        return
    total = sum(len(m) for _, _, m in results)
    print(f"\n  Pattern: {pattern!r}  —  {total} match(es) on {len(results)} line(s):")
    for lineno, line, matches in results:
        print(f"    Line {lineno:>6}: {line[:120]}")


def print_auto_detect(found: dict) -> None:
    if not found:
        print("\n  Auto-detect: nothing notable found.")
        return
    print("\n  Auto-detected patterns:")
    for category, items in found.items():
        print(f"    [{category.upper()}]  {len(items)} unique match(es)")
        for item in items[:10]:
            print(f"      • {item}")
        if len(items) > 10:
            print(f"      … and {len(items) - 10} more")


# ─────────────────────────────────────────────
#  Report export
# ─────────────────────────────────────────────

class Reporter:
    def __init__(self):
        self._lines: list[str] = []

    def add(self, text: str = "") -> None:
        self._lines.append(text)

    def save(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(self._lines))
        print(f"\nReport saved to: {path}")


# ─────────────────────────────────────────────
#  CLI
# ─────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="text_analyzer",
        description=(
            "Analyze text files — count words/lines/characters, find regex\n"
            "patterns, compare files with diff, and generate summaries for\n"
            "logs, source code, or documents."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python text_analyzer.py notes.txt
  python text_analyzer.py notes.txt --top-words 20
  python text_analyzer.py server.log --regex "ERROR|WARN"
  python text_analyzer.py server.log --auto-detect
  python text_analyzer.py old.txt new.txt --diff
  python text_analyzer.py logs/ --ext log --auto-detect
  python text_analyzer.py report.txt --output summary.txt
        """,
    )

    parser.add_argument(
        "paths",
        nargs="+",
        metavar="PATH",
        help="File(s) or directory/directories to analyze.",
    )
    parser.add_argument(
        "--top-words", "-w",
        type=int,
        default=10,
        metavar="N",
        help="Show top N most frequent words (default: 10).",
    )
    parser.add_argument(
        "--no-stopwords",
        action="store_true",
        help="Include common stopwords in the word frequency count.",
    )
    parser.add_argument(
        "--regex", "-r",
        metavar="PATTERN",
        default=None,
        help="Search for a regex pattern and show matching lines.",
    )
    parser.add_argument(
        "--case-sensitive",
        action="store_true",
        help="Make regex search case-sensitive (default: case-insensitive).",
    )
    parser.add_argument(
        "--auto-detect", "-a",
        action="store_true",
        help="Auto-detect errors, warnings, IPs, URLs, emails, dates in the file.",
    )
    parser.add_argument(
        "--diff",
        action="store_true",
        help="Compare two files using unified diff (requires exactly 2 paths).",
    )
    parser.add_argument(
        "--diff-context",
        type=int,
        default=3,
        metavar="N",
        help="Number of context lines for diff output (default: 3).",
    )
    parser.add_argument(
        "--ext",
        nargs="+",
        metavar="EXT",
        default=None,
        help="When scanning a directory, only include files with these extensions.",
    )
    parser.add_argument(
        "--output", "-o",
        metavar="FILE",
        default=None,
        help="Save the analysis report to a file.",
    )
    parser.add_argument(
        "--no-top-words",
        action="store_true",
        help="Skip the top words section.",
    )

    return parser.parse_args()


# ─────────────────────────────────────────────
#  Entry point
# ─────────────────────────────────────────────

def main() -> None:
    args = parse_args()
    report = Reporter()

    header = (
        "╔══════════════════════════════════════╗\n"
        "║       Text File Analyzer             ║\n"
        "╚══════════════════════════════════════╝"
    )
    print(header)
    report.add(header)

    # ── Diff mode ───────────────────────────
    if args.diff:
        if len(args.paths) != 2:
            print("[ERROR] --diff requires exactly 2 file paths.")
            sys.exit(1)
        path_a = Path(args.paths[0]).expanduser().resolve()
        path_b = Path(args.paths[1]).expanduser().resolve()
        print(f"\nComparing:\n  A: {path_a}\n  B: {path_b}\n")
        result = compare_files(path_a, path_b, context=args.diff_context)
        print(result)
        report.add(f"\nDiff: {path_a}  vs  {path_b}\n")
        report.add(result)
        if args.output:
            report.save(args.output)
        sys.exit(0)

    # ── Collect files ────────────────────────
    files = collect_files(args.paths, extensions=args.ext)
    if not files:
        print("\nNo files found to analyze.")
        sys.exit(0)

    total_stats: dict = {
        "lines": 0, "blank_lines": 0, "words": 0,
        "characters": 0, "characters_no_spaces": 0,
        "sentences": 0, "unique_words": 0,
    }
    all_words: list[str] = []

    for path in files:
        text = read_file(path)
        if text is None:
            continue

        size = path.stat().st_size
        stats = count_stats(text)

        # Accumulate totals
        for key in total_stats:
            if key != "unique_words":
                total_stats[key] += stats[key]
        all_words.extend(re.findall(r"\b[a-zA-Z]{2,}\b", text.lower()))

        # Print per-file stats
        print_stats(path, stats, size)
        report.add(f"\nFile: {path}")
        report.add(f"  Lines: {stats['lines']}  Words: {stats['words']}  "
                   f"Chars: {stats['characters']}")

        # Top words
        if not args.no_top_words:
            words = top_words(text, n=args.top_words,
                              exclude_common=not args.no_stopwords)
            print_top_words(words)
            report.add("\n  Top words:")
            for word, count in words:
                report.add(f"    {word}: {count}")

        # Regex search
        if args.regex:
            results = search_pattern(text, args.regex,
                                     case_sensitive=args.case_sensitive)
            print_pattern_results(results, args.regex)
            report.add(f"\n  Regex '{args.regex}': {len(results)} matching lines")
            for lineno, line, _ in results:
                report.add(f"    Line {lineno}: {line[:120]}")

        # Auto-detect
        if args.auto_detect:
            found = auto_detect(text)
            print_auto_detect(found)
            report.add("\n  Auto-detected:")
            for cat, items in found.items():
                report.add(f"    {cat}: {len(items)} unique matches")

    # ── Multi-file summary ───────────────────
    if len(files) > 1:
        total_stats["unique_words"] = len(set(all_words))
        print(f"\n{'═' * 60}")
        print(f"  SUMMARY — {len(files)} file(s) analyzed")
        print(f"{'═' * 60}")
        print(f"  Total lines      : {total_stats['lines']:,}")
        print(f"  Total words      : {total_stats['words']:,}  "
              f"(unique: {total_stats['unique_words']:,})")
        print(f"  Total characters : {total_stats['characters']:,}")
        print(f"  Total sentences  : {total_stats['sentences']:,}")
        report.add(f"\nSUMMARY — {len(files)} files")
        report.add(f"  Lines: {total_stats['lines']}  Words: {total_stats['words']}  "
                   f"Chars: {total_stats['characters']}")

    print()
    if args.output:
        report.save(args.output)


if __name__ == "__main__":
    main()
