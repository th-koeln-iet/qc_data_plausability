import pandas as pd


def summary_by_provider(catalog: pd.DataFrame) -> pd.DataFrame:
    return catalog.groupby('provider').agg(
        file_count=('remote_file', 'nunique'),
        avg_missing=('missing_ratio', 'mean'),
        avg_rows=('n_rows', 'mean')
    ).reset_index()


def summary_by_device(catalog: pd.DataFrame) -> pd.DataFrame:
    # Check if providers are unique per device, sanity check
    prov_counts = catalog.groupby('device_id')['provider'].nunique()
    multi_devices = prov_counts[prov_counts > 1]
    print("Following devices have more than 1 provider!")
    print(multi_devices)

    df = catalog.copy()
    df['is_osc'] = df['interval'] == 'Osc'
    return df.groupby('device_id').agg(
        provider=('provider', 'last'),
        file_count=('remote_file', 'nunique'),
        avg_missing=('missing_ratio', 'mean'),
        avg_rows=('n_rows', 'mean'),
        osc_count=('is_osc', 'sum')
    ).reset_index()


def detect_file_gaps(catalog: pd.DataFrame, interval='10min', expected_interval_s=600) -> pd.DataFrame:
    df_int = catalog[catalog['interval'] == interval].copy()
    gaps = []
    for device_id, df_dev in df_int.groupby('device_id', sort=False):
        df_sorted = df_dev.sort_values('t_min').copy()
        df_sorted['prev_t_max'] = df_sorted['t_max'].shift(1)
        df_sorted['gap_s'] = (df_sorted['t_min'] - df_sorted['prev_t_max']).dt.total_seconds()
        mask = df_sorted['gap_s'] > expected_interval_s
        if mask.any():
            grp = df_sorted.loc[mask, ['device_id', 'remote_file', 'prev_t_max', 't_min', 'gap_s']].copy()
            grp['missing_count'] = (grp['gap_s'] // expected_interval_s).astype(int) - 1
            gaps.append(grp)
    return pd.concat(gaps, ignore_index=True) if gaps else pd.DataFrame(columns=['device_id','remote_file','prev_t_max','t_min','gap_s','missing_count'])


def offline_counter(catalog: pd.DataFrame, reference_ts) -> pd.DataFrame:
    ref = pd.to_datetime(reference_ts)
    last_times = (
        catalog.groupby('device_id', sort=False)['t_max']
               .max().dropna().reset_index().rename(columns={'t_max':'last_t_max'})
    )
    last_times['hours_offline'] = (ref - last_times['last_t_max']) / pd.Timedelta(hours=1)
    return last_times[['device_id',
                       'last_t_max',
                       'hours_offline']]