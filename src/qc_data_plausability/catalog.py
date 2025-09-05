import os
import pandas as pd
import logging
from log_converter.nas_handler import NASHandler
from .parser import parse_filename, parse_provider
from .processor import process_file
from .config import CONFIG, FOLDER_MATCHING, DEFAULT_TARGET_DICT

logger = logging.getLogger(__name__)


def list_remote_h5(handler, path: str) -> list:
    files = []
    try:
        for entry in handler.sftp.listdir_attr(path):
            if entry.filename == '#recycle' or entry.filename == "RNG":
                continue
            rp = os.path.join(path, entry.filename).replace('\\', '/')
            if entry.st_mode & 0o40000:
                files.extend(list_remote_h5(handler, rp))
            elif entry.filename.endswith('.h5') and not entry.filename.startswith('Osc'):
                files.append(rp)
    except Exception as e:
        logger.error(f"Error listing {path}: {e}")
    return files


def build_catalog(cfg: dict = CONFIG) -> pd.DataFrame:
    handler = NASHandler(
        sftp_host=cfg['sftp_host'],
        sftp_port=cfg['sftp_port'],
        sftp_username=cfg['sftp_username'],
        private_key_path=cfg['private_key_path'],
        private_key_password=cfg['private_key_password'],
        local_folder=None,
        remote_folder=cfg['remote_folder'],
        folder_matching=FOLDER_MATCHING,
        default_target_dict=DEFAULT_TARGET_DICT
    )
    os.makedirs(CONFIG['stats_folder'], exist_ok=True)
    os.makedirs(os.path.dirname(CONFIG['catalog_path']), exist_ok=True)

    handler.connect_sftp()
    files = list_remote_h5(handler, cfg['remote_folder'])
    logger.info(f"Found {len(files)} .h5 files")
    if os.path.exists(cfg['catalog_path']):
        existing = pd.read_parquet(cfg['catalog_path'])
        processed = set(existing['remote_file'])
        to_process = [f for f in files if f not in processed]
        catalog = existing.copy()
        logger.info(f"Incremental: {len(to_process)} new files to process")
    else:
        to_process = files
        catalog = pd.DataFrame()
        logger.info("No existing catalog – processing all files")

    snap = cfg.get('snapshot_interval', 500)
    KNOWN_INTERVALS = {'1s', '2h', 'Ns', '10s', 'Mmin', '10min', '10T', '150T', 'BinIn', 'Osc', 'Hp'}
    stats_per_interval = {k: [] for k in KNOWN_INTERVALS}
    general_recs = []

    for idx, fpath in enumerate(to_process, start=1):
        general, stats = process_file(fpath, handler, idx)
        if general is None:
            continue

        general_recs.append(general)

        interval = general['interval']
        if interval in KNOWN_INTERVALS and stats is not None:
            stats_per_interval[interval].append(stats)

        # Schnappschuss
        if idx % snap == 0 or idx == len(to_process):
            pd.DataFrame(general_recs).to_parquet(cfg['catalog_path'], index=False)
            logger.info(f"Saved catalog snapshot with {len(general_recs)} entries")

            for k, dfs in stats_per_interval.items():
                if dfs:
                    path = os.path.join(cfg["stats_folder"], f'stats_{k}.parquet')
                    df_all = pd.concat(dfs, ignore_index=True)
                    if os.path.exists(path):
                        df_prev = pd.read_parquet(path)
                        df_all = pd.concat([df_prev, df_all], ignore_index=True)
                    df_all.to_parquet(path, index=False)
                    logger.info(f"Saved stats for interval '{k}' with {len(df_all)} rows")
                    stats_per_interval[k] = []

    handler.close_connection()
    logger.info(f"Final catalog build complete: {len(catalog)} records")
    return catalog