"""Core log filtering and (future) summarization helpers."""

from __future__ import annotations

from typing import IO, Iterable, Dict

_LEVEL_ORDER = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
_LEVEL_INDEX = {name: i for i, name in enumerate(_LEVEL_ORDER)}


def _parse_level(line: str) -> str | None:
    """Extract a log level from a line like ``"[INFO] message"``.

    Returns the uppercased level name, or ``None`` if the line does not start
    with a recognized ``[LEVEL]`` prefix.
    """

    line = line.lstrip()
    if not line.startswith("["):
        return None
    closing = line.find("]")
    if closing <= 1:
        return None
    level = line[1:closing].strip().upper()
    return level or None


def _is_at_or_above(level: str, min_level: str) -> bool:
    try:
        return _LEVEL_INDEX[level] >= _LEVEL_INDEX[min_level]
    except KeyError:
        return False


def filter_stream(infile: IO[str], outfile: IO[str], min_level: str = "INFO") -> None:
    """Filter log lines by minimum severity.

    Each input line is expected (but not required) to start with ``"[LEVEL]"``.
    Lines whose level is unknown or below ``min_level`` are discarded.
    """

    min_level = min_level.upper()
    for line in infile:
        level = _parse_level(line)
        if level is None:
            # Unknown or missing level: treat as below threshold.
            continue
        if _is_at_or_above(level, min_level):
            outfile.write(line)


def summarize_levels(lines: Iterable[str]) -> Dict[str, int]:
    """Summarize log levels from an iterable of lines.

    Parses each line to extract its log level using the same logic as
    :func:`_parse_level`. Returns a dictionary mapping level names to their
    counts.

    Lines without a recognizable level (no ``[LEVEL]`` prefix or unrecognized
    level name) are counted under the key ``"UNKNOWN"``.

    :param lines: An iterable of log line strings.
    :return: A dictionary with level names as keys and counts as values.
             Example: ``{"INFO": 10, "ERROR": 2, "UNKNOWN": 1}``

    Example::

        >>> lines = ["[INFO] Starting", "[ERROR] Failed", "No level here"]
        >>> summarize_levels(lines)
        {'INFO': 1, 'ERROR': 1, 'UNKNOWN': 1}
    """

    counts: Dict[str, int] = {}
    for line in lines:
        level = _parse_level(line)
        if level is None:
            level = "UNKNOWN"
        counts[level] = counts.get(level, 0) + 1
    return counts
