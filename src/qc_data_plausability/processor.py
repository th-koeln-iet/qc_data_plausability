import os
import json
import tempfile
import pandas as pd
import numpy as np
import logging
from .parser import parse_filename, parse_provider, detect_time_column


logger = logging.getLogger(__name__)


def process_file(remote_path: str, handler, idx):
    logger.info(f"#File: {idx} | Processing {remote_path}")
    local_path = tempfile.mktemp(suffix='.h5')
    handler.sftp.get(remote_path, local_path)

    # Lade Datei
    try:
        df = pd.read_hdf(local_path, '/data')
    except Exception:
        try:
            df = pd.read_hdf(local_path)
        except Exception as e:
            logger.warning(f"Failed to read {remote_path}: {e}")
            os.remove(local_path)
            return None, None
    os.remove(local_path)

    # Metadaten
    meta = parse_filename(remote_path)
    provider = parse_provider(remote_path)
    general = {
        'remote_file': remote_path,
        'provider': provider,
        'interval': meta['interval'],
        'device_id': meta['device_id'],
        'measurement_id': meta['measurement_id'],
        'file_timestamp': meta['file_ts'],
        'n_rows': len(df),
        'columns': json.dumps(list(df.columns))
    }

    try:
        time_col = detect_time_column(df)
        times = pd.to_datetime(df[time_col], errors='coerce').dropna().sort_values()
        general.update({
            't_min': times.min(),
            't_max': times.max(),
            'median_interval_s': times.diff().dt.total_seconds().median(),
            'max_gap_s': times.diff().dt.total_seconds().max()
        })
    except Exception:
        general.update({k: None for k in ['t_min', 't_max', 'median_interval_s', 'max_gap_s']})

    general['missing_ratio'] = df.isna().mean().max()

    # Stats
    df_num = df.select_dtypes(include=[np.number])
    stats = {}
    for col in df_num.columns:
        stats[f"{col}_mean"] = df_num[col].mean()
        stats[f"{col}_std"] = df_num[col].std()
        stats[f"{col}_min"] = df_num[col].min()
        stats[f"{col}_max"] = df_num[col].max()

    stats_df = pd.DataFrame([stats])
    stats_df.insert(0, 'remote_file', remote_path)

    return general, stats_df
