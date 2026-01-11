"""
vtod - Easily create large-scale video datasets from video URLs.

This package provides tools for downloading, processing, and packaging
video datasets at scale. It supports multiple output formats including
WebDataset, Parquet, TFRecord, and plain files.

Example usage:
    >>> from vtod import vtod
    >>> vtod(
    ...     url_list="videos.csv",
    ...     output_folder="dataset",
    ...     output_format="webdataset"
    ... )
"""

from .main import vtod

__version__ = "1.3.0"
__author__ = "Sai Santhosh V C"
__all__ = ["vtod"]
