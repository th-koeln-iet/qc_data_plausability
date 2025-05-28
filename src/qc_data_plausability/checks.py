import pandas as pd
import logging
from .catalog import build_catalog
from .summaries import summary_by_provider, summary_by_device, detect_file_gaps, offline_counter
from .config import CONFIG

logger = logging.getLogger(__name__)


def run_checks(cfg: dict = CONFIG):
    cat = pd.read_parquet(cfg['catalog_path'])
    prov = summary_by_provider(cat)
    dev = summary_by_device(cat)
    prov.to_csv('data/provider_summary.csv', index=False)
    dev.to_csv('data/device_summary.csv', index=False)
    logger.info(f"Provider summary: {len(prov)} rows")
    logger.info(f"Device summary: {len(dev)} rows")

    first_last = (
        cat.groupby('device_id', sort=False)
           .agg(first_measurement=('t_min', 'min'), last_measurement=('t_max', 'max'))
           .reset_index()
    )

    gaps_10min = detect_file_gaps(cat)
    if not gaps_10min.empty:
        gaps_10min = gaps_10min.merge(first_last, on='device_id', how='left')
        gaps_10min.rename(columns={'prev_t_max':'gap_start', 't_min':'gap_end'}, inplace=True)
        gaps_10min.to_csv('file_gaps_10min.csv', index=False)
        gap_summary = (
            gaps_10min.groupby('device_id', sort=False)
                      .agg(gap_events=('gap_s', 'count'), total_missing=('missing_count', 'sum'),
                           first_measurement=('first_measurement', 'first'), last_measurement=('last_measurement', 'first'))
                      .reset_index()
        )
        gap_summary.to_csv('data/gap_summary.csv', index=False)
        total_events = int(gap_summary['gap_events'].sum())
        total_missing = int(gap_summary['total_missing'].sum())
        logger.info(f"Detected {total_events} gap events across {len(gap_summary)} devices, totaling {total_missing} missing intervals")
    else:
        logger.info("No gaps >10 min detected in any device")

    offline_df = offline_counter(cat, pd.Timestamp.now())
    offline_df.to_csv('data/offline_report.csv', index=False)
    logger.info(f"Offline report: {len(offline_df)} devices measured")