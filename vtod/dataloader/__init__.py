"""
vtod dataloader.

This module provides utilities for loading video datasets created by vtod
into PyTorch-compatible formats for training and inference.

Example usage:
    >>> from vtod.dataloader import get_video_dataset
    >>> dataset = get_video_dataset(
    ...     urls="dataset/00000.tar",
    ...     batch_size=16,
    ...     decoder_kwargs={"fps": 10}
    ... )
"""

from .dataloader import get_video_dataset

__all__ = ["get_video_dataset"]
