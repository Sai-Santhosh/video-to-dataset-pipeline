# HDVILA-100M

HDVILA 100M is a dataset of 100M high-resolution videos from YouTube.

## Download the metadata

Download the HD VILA 100M metadata zip file from the official source. Unzip the metadata to create an `hdvila100m/` directory.

Next, we need to do some preprocessing to get this metadata formatted into a nice parquet. The following script will take the downloaded metadata `.jsonl` files and create a parquet with all the relevant information.

```python
import pandas as pd
import glob
import json
import os
import time
from datetime import datetime

def time_string_to_seconds(timestamp):
    hh,mm,s = timestamp.split(':')
    ss,ms = s.split('.')
    time = 3600*int(hh) +  60*int(mm) + int(ss) + int(ms)/1000
    return time

def convert_clip_list(clip_list):
    return [[time_string_to_seconds(x) for x in clip] for clip in clip_list]

parquet_dir = "/path/to/my/metadata/dir/"

data = []
for jsonl in sorted(glob.glob(f"{parquet_dir}*.jsonl")):
    path = os.path.join(parquet_dir, jsonl)
    with open(path, "r") as f:
        for line in f:
            json_obj = json.loads(line)
            clips = [
                json_obj['clip'][i]['span']
                for i in range(len(json_obj['clip']))
            ]

            out = {
                'video_id': json_obj['video_id'],
                'url': json_obj['url'],
                'clips': clips
            }
            data.append(out)

df = pd.DataFrame(data)
df['clips'] = df['clips'].map(lambda x: convert_clip_list(x))
df.to_parquet("hd_vila.parquet")
```

Once you run this, you should have a file `hd_vila.parquet` with all the relevant metadata.

## Create the config for Stage 1

Since we download these videos in HD we want to decrease the number of samples per shard (a good heuristic is having shards be ~1Gb). We also wanted to use fewer processes because the many shards being processed at once on a single machine exceeded RAM. Additionally we wanted to use slurm to process this dataset since we set up slurm distribution and it was easier to manage than pyspark. Finally we wanted to detect cuts for each video and place them in the metadata so we need to add a subsampler for that:

```yaml
subsampling:
    CutDetectionSubsampler:
        args:
            cut_detection_mode: "all"
            framerates: null
            threshold: 11.5
            min_scene_len: 15

reading:
    yt_args:
        download_size: 360
        download_audio_rate: 44100
        yt_metadata_args:
            writesubtitles: 'all'
            subtitleslangs: ['en']
            writeautomaticsub: True
            get_info: True
    timeout: 60
    sampler: null

storage:
    number_sample_per_shard: 100
    captions_are_subtitles: False

distribution:
    processes_count: 32
    thread_count: 32
    subjob_size: 10000
    distributor: "slurm"
    distributor_args:
        partition: "cpu64"
        n_nodes: 16
        account: "laion"
        cache_path: "/path/to/.slurm_cache"
```

## Stage 1 (Downloading + Cut Detection)

This command runs vtod on the input parquet and saves the videos and audio along with the metadata in the webdataset format.

```python
vtod(
    url_list='hd_vila.parquet',
    input_format='parquet',
    output_format='webdataset',
    output_folder='output_folder',
    url_col="url",
    enable_wandb=True,
    encode_formats={"video": "mp4", "audio": "m4a"},
    config="path/to/config.yaml"
)
```

## Stage 1 Performance

The downloading was performed on a cluster of 16 c6i cpu64 aws nodes (64 cpu cores) and takes approximately 28 hours. This includes downloading videos, audio, YouTube metadata, and performing cut detection on the videos (results are placed in the sample metadata).
