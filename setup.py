"""
vtod package setup configuration.

This package provides tools for creating large-scale video datasets from URLs.
"""
import os
from pathlib import Path

from setuptools import find_packages, setup

# Package metadata
NAME = "vtod"
VERSION = "1.3.0"
DESCRIPTION = "Easily create large-scale video datasets from video URLs"
AUTHOR = "Sai Santhosh V C"
URL = "https://github.com/Sai-Santhosh/video-to-dataset-pipeline"
LICENSE = "MIT"


def read_requirements(filename: str) -> list:
    """Read requirements from a file, filtering comments and empty lines."""
    filepath = os.path.join(os.path.dirname(__file__), filename)
    with open(filepath, encoding="utf-8") as f:
        return [
            line.strip()
            for line in f.readlines()
            if line.strip() and not line.startswith("#")
        ]


def read_long_description() -> str:
    """Read the README file for long description."""
    readme_path = Path(__file__).parent / "README.md"
    with readme_path.open(encoding="utf-8") as f:
        return f.read()


if __name__ == "__main__":
    setup(
        name=NAME,
        version=VERSION,
        license=LICENSE,
        description=DESCRIPTION,
        long_description=read_long_description(),
        long_description_content_type="text/markdown",
        author=AUTHOR,
        url=URL,
        packages=find_packages(),
        include_package_data=True,
        entry_points={
            "console_scripts": [
                "vtod=vtod.main:main",
            ],
        },
        data_files=[
            (
                ".",
                [
                    "README.md",
                    "vtod/configs/caption.yaml",
                    "vtod/configs/default.yaml",
                    "vtod/configs/downsample_ml.yaml",
                    "vtod/configs/optical_flow.yaml",
                ],
            )
        ],
        install_requires=read_requirements("requirements.txt"),
        python_requires=">=3.7",
        keywords=[
            "machine learning",
            "video",
            "dataset",
            "deep learning",
            "pytorch",
            "webdataset",
        ],
        classifiers=[
            "Development Status :: 4 - Beta",
            "Intended Audience :: Developers",
            "Intended Audience :: Science/Research",
            "Topic :: Scientific/Engineering :: Artificial Intelligence",
            "Topic :: Multimedia :: Video",
            "License :: OSI Approved :: MIT License",
            "Programming Language :: Python :: 3",
            "Programming Language :: Python :: 3.7",
            "Programming Language :: Python :: 3.8",
            "Programming Language :: Python :: 3.9",
            "Programming Language :: Python :: 3.10",
            "Programming Language :: Python :: 3.11",
            "Operating System :: OS Independent",
        ],
    )
