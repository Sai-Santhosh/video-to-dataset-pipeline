# vtod

**Easily create large-scale video datasets from video URLs.**

> Download and process 10M+ videos efficiently with distributed processing support.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                                 VTOD PIPELINE                                   │
└─────────────────────────────────────────────────────────────────────────────────┘

  ┌──────────────────┐
  │   INPUT SOURCES  │
  │                  │
  │  • CSV / TSV     │
  │  • Parquet       │
  │  • JSON          │
  │  • WebDataset    │
  │  • URL List      │
  └────────┬─────────┘
           │
           ▼
  ┌──────────────────┐      ┌─────────────────────────────────────────────────┐
  │   INPUT SHARDER  │      │              DISTRIBUTION LAYER                 │
  │                  │      │                                                 │
  │  Splits input    │─────▶│  ┌─────────────┐ ┌─────────────┐ ┌───────────┐  │
  │  into chunks     │      │  │ Multiproc   │ │  PySpark    │ │   Slurm   │  │
  │  for parallel    │      │  │ (default)   │ │  (cluster)  │ │   (HPC)   │  │
  │  processing      │      │  └─────────────┘ └─────────────┘ └───────────┘  │
  └──────────────────┘      └────────────────────────┬────────────────────────┘
                                                     │
                                                     ▼
                            ┌─────────────────────────────────────────────────┐
                            │                   WORKERS                       │
                            │                                                 │
                            │  ┌─────────────────────────────────────────┐    │
                            │  │            DOWNLOAD WORKER              │    │
                            │  │  • yt-dlp (YouTube, 1000+ sites)       │    │
                            │  │  • Direct URL downloads                 │    │
                            │  │  • Retry logic & error handling         │    │
                            │  └─────────────────────────────────────────┘    │
                            │                                                 │
                            │  ┌─────────────────────────────────────────┐    │
                            │  │            SUBSET WORKER                │    │
                            │  │  • Clipping & trimming                  │    │
                            │  │  • Resolution adjustment                │    │
                            │  │  • Frame rate subsampling               │    │
                            │  │  • Cut detection                        │    │
                            │  └─────────────────────────────────────────┘    │
                            │                                                 │
                            │  ┌─────────────────────────────────────────┐    │
                            │  │         OPTICAL FLOW WORKER             │    │
                            │  │  • Motion vector extraction             │    │
                            │  │  • Multiple algorithm support           │    │
                            │  └─────────────────────────────────────────┘    │
                            │                                                 │
                            │  ┌─────────────────────────────────────────┐    │
                            │  │           CAPTION WORKER                │    │
                            │  │  • Video captioning                     │    │
                            │  │  • Subtitle processing                  │    │
                            │  └─────────────────────────────────────────┘    │
                            │                                                 │
                            │  ┌─────────────────────────────────────────┐    │
                            │  │           WHISPER WORKER                │    │
                            │  │  • Audio transcription                  │    │
                            │  │  • Speech-to-text                       │    │
                            │  └─────────────────────────────────────────┘    │
                            └────────────────────────┬────────────────────────┘
                                                     │
                                                     ▼
                            ┌─────────────────────────────────────────────────┐
                            │                 SUBSAMPLERS                     │
                            │                                                 │
                            │  ┌───────────────┐  ┌───────────────────────┐   │
                            │  │ Resolution    │  │ Frame Subsampler      │   │
                            │  │ Subsampler    │  │ (FPS adjustment)      │   │
                            │  └───────────────┘  └───────────────────────┘   │
                            │                                                 │
                            │  ┌───────────────┐  ┌───────────────────────┐   │
                            │  │ Clipping      │  │ Cut Detection         │   │
                            │  │ Subsampler    │  │ Subsampler            │   │
                            │  └───────────────┘  └───────────────────────┘   │
                            │                                                 │
                            │  ┌───────────────┐  ┌───────────────────────┐   │
                            │  │ Audio Rate    │  │ FFprobe               │   │
                            │  │ Subsampler    │  │ Subsampler            │   │
                            │  └───────────────┘  └───────────────────────┘   │
                            │                                                 │
                            │  ┌───────────────┐  ┌───────────────────────┐   │
                            │  │ Optical Flow  │  │ Whisper               │   │
                            │  │ Subsampler    │  │ Subsampler            │   │
                            │  └───────────────┘  └───────────────────────┘   │
                            └────────────────────────┬────────────────────────┘
                                                     │
                                                     ▼
                            ┌─────────────────────────────────────────────────┐
                            │                OUTPUT SHARDER                   │
                            │                                                 │
                            │  Organizes processed samples into shards        │
                            │  with configurable samples per shard            │
                            └────────────────────────┬────────────────────────┘
                                                     │
                                                     ▼
  ┌─────────────────────────────────────────────────────────────────────────────┐
  │                              OUTPUT FORMATS                                 │
  │                                                                             │
  │   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐        │
  │   │  WebDataset │  │   Parquet   │  │  TFRecord   │  │    Files    │        │
  │   │   (.tar)    │  │  (.parquet) │  │ (.tfrecord) │  │  (folders)  │        │
  │   └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘        │
  │                                                                             │
  │   Supports: Local, S3, GCS, HDFS via fsspec                                 │
  └─────────────────────────────────────────────────────────────────────────────┘


  ┌─────────────────────────────────────────────────────────────────────────────┐
  │                              DATA FLOW SUMMARY                              │
  │                                                                             │
  │   Input URLs ──▶ Sharding ──▶ Distribution ──▶ Workers ──▶ Subsamplers     │
  │                                                              │              │
  │                              Output Shards ◀── Output Writer ◀─┘            │
  └─────────────────────────────────────────────────────────────────────────────┘
```

---

## Features

- **Multi-source Support**: Download from YouTube and 1000+ sites via yt-dlp
- **Flexible Output Formats**: WebDataset, Parquet, TFRecord, or plain files
- **Video Processing**: Resolution adjustment, frame rate subsampling, clipping, cut detection
- **Audio Extraction**: Separate audio streams with configurable formats
- **Optical Flow**: Built-in optical flow computation
- **Distributed Processing**: Multiprocessing, PySpark, and Slurm support
- **Incremental Downloads**: Resume interrupted downloads seamlessly
- **Cloud Storage**: Works with S3, GCS, HDFS via fsspec

---

## Installation

```bash
pip install vtod
```

For development installation:

```bash
git clone https://github.com/Sai-Santhosh/video-to-dataset-pipeline.git
cd vtod
pip install -e .
```

**macOS Note**: Replace `decord` with `eva_decord` in `requirements.txt`.

---

## Quick Start

### 1. Create Input CSV

```csv
url,caption
https://example.com/video1.mp4,First video description
https://example.com/video2.mp4,Second video description
```

### 2. Run Pipeline

```bash
vtod \
    --url_list="videos.csv" \
    --url_col="url" \
    --caption_col="caption" \
    --output_folder="dataset"
```

### 3. Load Dataset

```python
from vtod.dataloader import get_video_dataset

dataset = get_video_dataset(
    urls="dataset/00000.tar",
    batch_size=16,
    decoder_kwargs={"fps": 10, "num_threads": 4}
)

for batch in dataset:
    videos = batch["mp4"]   # (B, T, H, W, C)
    captions = batch["txt"]
```

---

## Output Structure

```
output-folder/
├── 00000.tar              # Shard file
│   ├── 00000.mp4          # Video
│   ├── 00000.txt          # Caption
│   ├── 00000.json         # Metadata
│   └── ...
├── 00000.parquet          # Metadata parquet
├── 00000_stats.json       # Shard statistics
└── ...
```

### Output Format Options

| Format | Description | Best For |
|--------|-------------|----------|
| `files` | Plain files in subdirectories | Debugging, small datasets |
| `webdataset` | Samples in TAR files | Most use cases |
| `parquet` | Columnar format with bytes | PySpark ecosystems |
| `tfrecord` | TensorFlow's format | TensorFlow workflows |
| `dummy` | No output | Performance testing |

---

## Configuration

### Command Line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `url_list` | required | Input URLs (CSV, Parquet, etc.) |
| `output_folder` | `"dataset"` | Output directory |
| `output_format` | `"files"` | Output format |
| `input_format` | `"csv"` | Input format |
| `encode_formats` | `{"video": "mp4"}` | Encoding formats |
| `stage` | `"download"` | Processing stage |
| `url_col` | `"url"` | URL column name |
| `caption_col` | `None` | Caption column name |
| `clip_col` | `None` | Clip timeframes column |
| `enable_wandb` | `False` | Enable W&B logging |
| `incremental_mode` | `"incremental"` | Resume mode |
| `config` | `"default"` | Config preset or path |

### Configuration File

```yaml
subsampling:
    ResolutionSubsampler:
        args:
            video_size: 224
            resize_mode: "scale,crop,pad"
    FrameSubsampler:
        args:
            frame_rate: 5

reading:
    yt_args:
        download_size: 360
        download_audio_rate: 44100
    timeout: 60

storage:
    number_sample_per_shard: 1000
    oom_shard_count: 5

distribution:
    processes_count: 16
    thread_count: 32
    subjob_size: 1000
    distributor: "multiprocessing"
```

See [docs/API.md](docs/API.md) for complete configuration reference.

---

## Distribution Modes

### Multiprocessing (Default)

```yaml
distribution:
    distributor: "multiprocessing"
    processes_count: 16
```

### PySpark (Cluster)

```bash
pip install pyspark
```

```yaml
distribution:
    distributor: "pyspark"
    processes_count: 100
    subjob_size: 1000
```

### Slurm (HPC)

```yaml
distribution:
    distributor: "slurm"
    distributor_args:
        cpus_per_task: 96
        job_name: "vtod"
        partition: "gpu"
        n_nodes: 4
```

---

## File System Support

Supports multiple backends via fsspec:

- **Local**: Default filesystem
- **S3**: `s3://bucket/path`
- **GCS**: `gcs://bucket/path`
- **HDFS**: `hdfs://namenode/path`

---

## Processing Stages

| Stage | Description |
|-------|-------------|
| `download` | Download videos from URLs |
| `subset` | Apply subsamplers to existing dataset |
| `optical_flow` | Compute optical flow |
| `caption` | Generate video captions |
| `whisper` | Transcribe audio with Whisper |

---

## Subsamplers

| Subsampler | Description |
|------------|-------------|
| `ResolutionSubsampler` | Resize video to target resolution |
| `FrameSubsampler` | Adjust frame rate |
| `ClippingSubsampler` | Extract clips from videos |
| `CutDetectionSubsampler` | Detect scene cuts |
| `AudioRateSubsampler` | Resample audio |
| `FFprobeSubsampler` | Extract video metadata |
| `OpticalFlowSubsampler` | Compute optical flow |
| `WhisperSubsampler` | Transcribe audio |

---

## Development

```bash
# Setup
pip install -e .
pip install -r requirements-dev.txt

# Run tests
make test

# Format code
make black

# Lint
make lint
```

---

## License

MIT License
