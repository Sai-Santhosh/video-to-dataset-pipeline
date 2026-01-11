"""
vtod stage workers.

This module provides worker classes for different processing stages:
- DownloadWorker: Downloads videos from URLs and processes them
- SubsetWorker: Reprocesses existing WebDataset archives
- OpticalFlowWorker: Computes optical flow from videos
- CaptionWorker: Generates captions using vision-language models
- WhisperWorker: Transcribes audio using Whisper
"""

from .download_worker import DownloadWorker
from .subset_worker import SubsetWorker
from .optical_flow_worker import OpticalFlowWorker
from .whisper_worker import WhisperWorker
from .caption_worker import CaptionWorker
