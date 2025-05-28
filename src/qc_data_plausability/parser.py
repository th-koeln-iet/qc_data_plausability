import os
from datetime import datetime
import numpy as np
import pandas as pd

# Known interval prefixes
KNOWN_INTERVALS = {'1s', '2h', 'Ns', '10s', 'Mmin', '10min', '10T', '150T', 'BinIn', 'Osc', 'Hp'}


def parse_filename(fname):
    basename = os.path.basename(fname)
    name, _ = os.path.splitext(basename)
    parts = name.split('-')
    rec = {'interval': None, 'device_id': None, 'file_ts': None, 'measurement_id': None}
    # Prefixed filenames
    if parts and parts[0] in KNOWN_INTERVALS:
        rec['interval'] = parts[0]
        if len(parts) >= 4:
            rec['device_id'], ts_str, rec['measurement_id'] = parts[1:4]
        elif len(parts) == 3:
            rec['device_id'], ts_str = parts[1:3]
        try:
            rec['file_ts'] = datetime.fromtimestamp(int(ts_str))
        except:
            rec['file_ts'] = None
    else:
        # Unprefixed: assume device-ts-meas
        if len(parts) >= 3:
            rec['device_id'], ts_str, rec['measurement_id'] = parts[:3]
            try:
                rec['file_ts'] = datetime.fromtimestamp(int(ts_str))
            except:
                rec['file_ts'] = None
    return rec


def parse_provider(remote_path):
    parts = remote_path.strip('/').split('/')
    if 'Messdaten' in parts:
        idx = parts.index('Messdaten')
        if idx + 1 < len(parts):
            return parts[idx + 1]
    return None


def detect_time_column(df: pd.DataFrame) -> str:
    # 1) Already datetime dtype
    for c in df.columns:
        if np.issubdtype(df[c].dtype, np.datetime64):
            return c
    # 2) Name-based hint
    for c in df.columns:
        if 'time' in c.lower():
            return c
    # 3) Parse strings/numbers
    best, cnt = None, 0
    total = len(df)
    for c in df.columns:
        try:
            parsed = pd.to_datetime(df[c], errors='coerce')
            n = parsed.notna().sum()
        except Exception:
            n = 0
        if n > cnt:
            best, cnt = c, n
    if best and total > 0 and (cnt / total) >= 0.9:
        return best
    return None