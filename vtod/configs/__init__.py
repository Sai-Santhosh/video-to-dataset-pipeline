"""
vtod configuration presets.

This module provides pre-configured settings for common use cases:
- default: Basic download without subsampling
- downsample_ml: ML-optimized preprocessing (224x224, 5 FPS, cut detection)
- optical_flow: Optical flow computation from existing datasets
- caption: Video captioning using vision-language models

Custom configs can be loaded by passing a YAML file path to the config parameter.
"""
import os
from omegaconf import OmegaConf

_CONFIGS_PATH = os.path.dirname(os.path.realpath(__file__))

CONFIGS = {
    "default": OmegaConf.load(os.path.join(_CONFIGS_PATH, "default.yaml")),
    "downsample_ml": OmegaConf.load(os.path.join(_CONFIGS_PATH, "downsample_ml.yaml")),
    "optical_flow": OmegaConf.load(os.path.join(_CONFIGS_PATH, "optical_flow.yaml")),
    "caption": OmegaConf.load(os.path.join(_CONFIGS_PATH, "caption.yaml")),
}

__all__ = ["CONFIGS"]
