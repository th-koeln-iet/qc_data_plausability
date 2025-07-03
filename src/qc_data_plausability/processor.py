import os
import json
import tempfile
import pandas as pd
import numpy as np
import logging
from .parser import parse_filename, parse_provider, detect_time_column

logger = logging.getLogger(__name__)


def process_file(remote_path: str, handler, idx) -> list:
    logger.info(f"#File: {idx} | Processing {remote_path}")
    local_path = tempfile.mktemp(suffix='.h5')
    handler.sftp.get(remote_path, local_path)
    # load HDF5
    try:
        df = pd.read_hdf(local_path, '/data')
    except Exception:
        try:
            df = pd.read_hdf(local_path)
        except Exception as e:
            logger.warning(f"Failed to read {remote_path}: {e}")
            os.remove(local_path)
            return []
    os.remove(local_path)

    meta = parse_filename(remote_path)
    provider = parse_provider(remote_path)
    rec = {
        'remote_file': remote_path,
        'provider': provider,
        'interval': meta['interval'],
        'device_id': meta['device_id'],
        'measurement_id': meta['measurement_id'],
        'file_timestamp': meta['file_ts'],
        'n_rows': len(df),
        'columns': json.dumps(list(df.columns))
    }
    # Time metrics
    try:
        time_col = detect_time_column(df)
        times = pd.to_datetime(df[time_col], errors='coerce').dropna().sort_values()
        rec.update({
            't_min': times.min(),
            't_max': times.max(),
            'median_interval_s': times.diff().dt.total_seconds().median(),
            'max_gap_s': times.diff().dt.total_seconds().max()
        })
    except Exception:
        rec.update({k: None for k in ['t_min','t_max','median_interval_s','max_gap_s']})

    # Missingness
    rec['missing_ratio'] = df.isna().mean().max()
    # Numeric stats
    for c in df.select_dtypes(include=[np.number]):
        rec[f"{c}_mean"] = df[c].mean()
        rec[f"{c}_std"] = df[c].std()
        rec[f"{c}_min"] = df[c].min()
        rec[f"{c}_max"] = df[c].max()

    return [rec]