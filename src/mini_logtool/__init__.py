"""Minimal text log processing helpers.

The public API currently includes:

- :func:`filter_stream` — filter log lines by severity.
- :func:`summarize_levels` — planned feature to compute summary statistics
  over log levels; currently unimplemented in the baseline.
"""

from .filter import filter_stream, summarize_levels

__all__ = ["filter_stream", "summarize_levels"]
