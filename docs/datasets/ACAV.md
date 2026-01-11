# ACAV100M

ACAV100M is a dataset of 100M videos with high audio-visual correspondence.

## Download the metadata

Download the ACAV100M metadata from the official source. This includes the YouTube ID, start time, and end time. For vtod you need to preprocess this file:
1. Create a column with the link instead of just the ID: f"youtube.com/watch?v={youtubeID}"
```python
df["video_link"] = df.apply(lambda row: f"https://youtube.com/watch?v={row['videoID']}", axis=1)
```
2. Create a column for the timespan consistent with vtod expected clip format: [[start, end]]
```python
df["clips"] = df.apply(lambda row: [[row['start'], row['end']]], axis=1)
```

## Create the appropriate vtod config

Since we only want to download 10 second clips we can allow for more samples per shard than usual. Also since this is a massive dataset we want to use a different distributor like pyspark. We also want to specify that we should download the metadata of the video and include that into the json file of each sample using the `yt_metadata_args`.

```yaml
subsampling: {}

reading:
    yt_args:
        download_size: 360
        download_audio_rate: 44100
        yt_metadata_args:
            get_info: True
    timeout: 60
    sampler: null

storage:
    number_sample_per_shard: 2000
    captions_are_subtitles: False

distribution:
    processes_count: 96
    thread_count: 48
    subjob_size: 10000
    distributor: "pyspark"
```

## Download the videos with vtod

This command runs vtod on the input table and saves the video clips along with the metadata in the webdataset format.

```python
vtod(
    url_list="ACAV100M_clip_unique.parquet",
    output_folder="output_folder",
    output_format="webdataset",
    input_format="parquet",
    url_col="video_link",
    caption_col="title",
    clip_col="clips",
    save_additional_columns=["videoID", "start", "end"],
    enable_wandb=True,
    config="path/to/config.yaml"
)
```

## Performance

The job ran on 64 nodes with 48 CPU cores each and processed the dataset in 7 hours. This was a 60M subset of unique videos from ACAV100M. The title and description of the videos were pre-extracted and placed in the parquet file, and the clip timespan was formatted for vtod. Performance achieved: 0.8 vid/s/core (~100MB/s/core).
