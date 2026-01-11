"""
vtod subsamplers.

This module provides subsampler classes for transforming video and audio:
- AudioRateSubsampler: Adjust audio sample rate
- ClippingSubsampler: Split videos into clips based on timestamps
- CutDetectionSubsampler: Detect scene cuts in videos
- FFProbeSubsampler: Extract video metadata using FFProbe
- FrameSubsampler: Adjust video frame rate
- NoOpSubsampler: Pass-through subsampler (no transformation)
- OpticalFlowSubsampler: Compute optical flow between frames
- ResolutionSubsampler: Resize videos to target resolution
- CaptionSubsampler: Generate video captions
- WhisperSubsampler: Transcribe audio using Whisper
"""

from .audio_rate_subsampler import AudioRateSubsampler
from .clipping_subsampler import ClippingSubsampler, _get_seconds, _split_time_frame, Streams
from .frame_subsampler import FrameSubsampler
from .ffprobe_subsampler import FFProbeSubsampler
from .noop_subsampler import NoOpSubsampler
from .resolution_subsampler import ResolutionSubsampler
from .cut_detection_subsampler import CutDetectionSubsampler
from .optical_flow_subsampler import OpticalFlowSubsampler
from .whisper_subsampler import WhisperSubsampler
from .caption_subsampler import CaptionSubsampler
