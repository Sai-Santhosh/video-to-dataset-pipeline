"""
No-operation subsampler for pass-through processing.

This subsampler wraps metadata in a list without modifying streams,
used when no transformation is needed but the interface requires a subsampler.
"""
from .subsampler import Subsampler


class NoOpSubsampler(Subsampler):
    """Pass-through subsampler that performs no transformation."""

    def __init__(self):
        pass

    def __call__(self, streams, metadata):
        """Return streams unchanged, metadata wrapped in list for broadcast compatibility."""
        return streams, [metadata], None
