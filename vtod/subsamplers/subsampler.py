"""
Base subsampler class.

All vtod subsamplers inherit from this base class.
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple


class Subsampler(ABC):
    """
    Abstract base class for all subsamplers.

    Subsamplers transform video/audio streams and their associated metadata.
    Each subsampler receives streams (dict of modality -> list of bytes)
    and metadata (dict), and returns transformed versions along with
    any error messages.
    """

    @abstractmethod
    def __call__(
        self,
        streams: Dict[str, List[bytes]],
        metadata: Dict[str, Any],
    ) -> Tuple[Dict[str, List[bytes]], Any, Optional[str]]:
        """
        Process streams and metadata.

        Args:
            streams: Dictionary mapping modality ('video', 'audio') to list of byte streams.
            metadata: Dictionary containing sample metadata.

        Returns:
            Tuple of (processed_streams, processed_metadata, error_message).
            error_message is None on success.
        """
        raise NotImplementedError("Subsampler must implement __call__")
