"""Optical flow worker module for computing optical flow from video datasets."""
import time
import pyarrow as pa
import traceback
import io
import numpy as np
import fsspec
import webdataset as wds

from vtod.logger import CappedCounter, write_stats
from vtod.subsamplers import OpticalFlowSubsampler
from vtod.dataloader import get_video_dataset


def numpy_npy_dumps(numpy_array):
    """
    Dump a numpy array into a bytestring using numpy npy format.

    Args:
        numpy_array (numpy.ndarray): A numpy array.

    Returns:
        bytes: A bytestring representing the numpy array.
    """

    stream = io.BytesIO()
    np.save(stream, numpy_array)
    return stream.getvalue()


class OpticalFlowWorker:
    """
    Worker class for computing optical flow from video datasets.

    This worker reads video shards, computes optical flow between frames,
    and saves the results as numpy arrays along with flow statistics.

    Attributes:
        sample_writer_class: The class used to write samples.
        output_folder: The folder to write the output.
        encode_formats: Dictionary mapping modality to encoding format.
        config: Configuration dictionary for processing.
        optical_flow_subsampler: The OpticalFlowSubsampler instance for computation.
    """

    def __init__(
        self,
        sample_writer_class,
        output_folder,
        encode_formats,
        is_slurm_task,
        config,
    ) -> None:
        self.sample_writer_class = sample_writer_class
        self.output_folder = output_folder
        self.encode_formats = encode_formats
        self.save_caption = False
        self.config = config

        self.optical_flow_subsampler = OpticalFlowSubsampler(
            **self.config["subsampling"]["OpticalFlowSubsampler"]["args"],
            is_slurm_task=is_slurm_task,
        )

    def __call__(
        self,
        row,
    ):
        try:
            self.process_shard(row)
            return (True, row)
        except Exception as err:  # pylint: disable=broad-except
            traceback.print_exc()
            print(f"shard {row[0]} failed with error {err}")
            return (False, row)

    def process_shard(
        self,
        row,
    ):
        """
        Process a video shard using the OpticalFlowSubsampler.

        Args:
            row (tuple): A tuple containing the shard and shard_id.

        Raises:
            Except
        """
        shard, shard_id = row
        start_time = time.time()

        try:
            fs, shard_path = fsspec.core.url_to_fs(shard[: -len(".tar")] + ".parquet")

            with fs.open(shard_path, "rb") as f:
                df = pa.parquet.read_table(f)
                schema = df.schema
        except Exception as e:  # pylint: disable=broad-except,unused-variable
            fields = [
                pa.field("key", pa.string()),
                pa.field("status", pa.string()),
                pa.field("error_message", pa.string()),
            ]
            schema = pa.schema(fields)

        status_dict = CappedCounter()

        # give schema to writer
        sample_writer = self.sample_writer_class(
            shard_id,
            self.output_folder,
            self.save_caption,
            self.config["storage"]["oom_shard_count"],
            schema,
            self.encode_formats,
        )

        successes = 0
        failed_to_subsample = 0

        dset = get_video_dataset(
            urls=shard,
            batch_size=1,
            decoder_kwargs=self.config["reading"]["dataloader_args"]["decoder_kwargs"],
            resize_size=self.config["reading"]["dataloader_args"]["resize_size"],
            crop_size=None,
            enforce_additional_keys=[],
            return_always=True,
            handler=wds.warn_and_continue,
        )
        count = 0
        for sample in dset:
            count += 1
            corrupted = sample["__corrupted__"][0]
            key = sample["__key__"][0]
            dummy_npy = numpy_npy_dumps(np.array([]))
            if corrupted:
                url = sample["__url__"][0]
                meta = {}
                meta["url"] = url
                meta["key"] = key
                error_message = "corrupted sample"
                failed_to_subsample += 1
                status = "failed_to_subsample"
                status_dict.increment(error_message)
                meta["status"] = status
                meta["error_message"] = error_message
                meta["__corrupted__"] = True
                sample_writer.write(
                    {"optical_flow": dummy_npy},
                    key,
                    None,
                    meta,
                )
                continue
            meta = sample["json"][0]
            streams = {}
            frames = np.array(sample.get("mp4")[0]).astype(np.float32)
            optical_flow, metrics, error_message = self.optical_flow_subsampler(frames)

            if error_message is not None:
                failed_to_subsample += 1
                status = "failed_to_subsample"
                status_dict.increment(error_message)
                meta["status"] = status
                meta["error_message"] = error_message
                meta["__corrupted__"] = True
                sample_writer.write(
                    {"optical_flow": dummy_npy},
                    key,
                    None,
                    meta,
                )
                continue

            successes += 1
            status = "success"
            status_dict.increment(status)
            meta["status"] = status
            meta["__corrupted__"] = False

            mean_magnitude, mean_magnitude_per_frame = metrics
            meta["mean_optical_flow_magnitude"] = mean_magnitude
            meta["mean_optical_flow_magnitude_per_frame"] = mean_magnitude_per_frame
            meta["optical_flow_fps"] = self.config["reading"]["dataloader_args"]["decoder_kwargs"]["fps"]
            meta["optical_flow_downsample_size"] = self.config["reading"]["dataloader_args"]["resize_size"]
            meta["optical_flow_dtype"] = str(self.optical_flow_subsampler.dtype)

            streams["optical_flow"] = numpy_npy_dumps(optical_flow)
            sample_writer.write(
                streams,
                key,
                None,
                meta,
            )

        sample_writer.close()
        end_time = time.time()

        write_stats(
            self.output_folder,
            shard_id,
            count,  # count
            successes,
            0,  # failed to download
            failed_to_subsample,
            0,  # bytes downloaded
            start_time,
            end_time,
            status_dict,
            self.config["storage"]["oom_shard_count"],
        )
