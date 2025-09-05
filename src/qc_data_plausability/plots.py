import matplotlib
matplotlib.use('TkAgg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors


def plot_device_summary(path):
    df = pd.read_csv(path)
    # Bar plot: file count per device
    plt.figure()
    df_sorted = df.sort_values('file_count', ascending=False)
    plt.bar(df_sorted['device_id'], df_sorted['file_count'])
    plt.xticks(rotation=90)
    plt.xlabel('Device ID')
    plt.ylabel('File Count')
    plt.title('File Count per Device')
    plt.tight_layout()
    plt.show()

    # Scatter: avg_missing vs avg_rows
    plt.figure()
    plt.scatter(df['avg_missing'], df['avg_rows'])
    plt.xlabel('Average Missing Ratio')
    plt.ylabel('Average Rows')
    plt.title('Missing Ratio vs Rows per Device')
    plt.tight_layout()
    plt.show()


def plot_provider_summary(path):
    df = pd.read_csv(path)
    # Bar plot: file count per provider
    plt.figure()
    df_sorted = df.sort_values('file_count', ascending=False)
    plt.bar(df_sorted['provider'], df_sorted['file_count'])
    plt.xticks(rotation=45)
    plt.xlabel('Provider')
    plt.ylabel('File Count')
    plt.title('File Count per Provider')
    plt.tight_layout()
    plt.savefig("plots/provider_filecount.png", dpi=300, bbox_inches="tight")
    # plt.show()
    #
    # Scatter: avg_missing vs avg_rows
    plt.figure()
    plt.scatter(df['avg_missing'], df['avg_rows'])
    plt.xlabel('Average Missing Ratio')
    plt.ylabel('Average Rows')
    plt.title('Missing Ratio vs Rows per Provider')
    plt.tight_layout()
    plt.savefig("plots/missing_ratio.png", dpi=300, bbox_inches="tight")
    # plt.show()


def plot_gap_summary(path):
    df = pd.read_csv(path)
    # Bar plot: gap count per entity (device or provider)
    if 'device_id' in df.columns:
        index_col = 'device_id'
        title_entity = 'Device'
    else:
        index_col = 'provider'
        title_entity = 'Provider'

    plt.figure()
    df_sorted = df.sort_values('gap_count', ascending=False)
    plt.bar(df_sorted[index_col], df_sorted['gap_count'])
    plt.xticks(rotation=90)
    plt.xlabel(title_entity)
    plt.ylabel('Gap Count')
    plt.title(f'Gap Count per {title_entity}')
    plt.tight_layout()
    plt.savefig("plots/gaps.png", dpi=300, bbox_inches="tight")

    if 'avg_gap_duration' in df.columns:
        plt.figure()
        plt.bar(df_sorted[index_col], df_sorted['avg_gap_duration'])
        plt.xticks(rotation=90)
        plt.xlabel(title_entity)
        plt.ylabel('Average Gap Duration')
        plt.title(f'Average Gap Duration per {title_entity}')
        plt.tight_layout()
        plt.savefig("plots/gap_duration.png", dpi=300, bbox_inches="tight")
        # plt.show()


def plot_file_gaps(path):
    df = pd.read_csv(path, parse_dates=['gap_start', 'gap_end'])
    # Compute durations in minutes
    df['duration_min'] = (df['gap_end'] - df['gap_start']).dt.total_seconds() / 60

    # Histogram of gap durations
    plt.figure()
    plt.hist(df['duration_min'], bins=50)
    plt.xlabel('Gap Duration (minutes)')
    plt.ylabel('Frequency')
    plt.title('Distribution of Gap Durations')
    plt.tight_layout()
    plt.savefig("plots/gap_duration.png", dpi=300, bbox_inches="tight")
    # plt.show()

    # Time series: daily gap count
    df['date'] = df['gap_start'].dt.date
    daily_counts = df.groupby('date').size().reset_index(name='count')
    plt.figure()
    plt.plot(daily_counts['date'], daily_counts['count'])
    plt.xlabel('Date')
    plt.ylabel('Gap Count')
    plt.title('Daily Gap Count')
    plt.tight_layout()
    plt.savefig("plots/gap_count.png", dpi=300, bbox_inches="tight")
    # plt.show()


def plot_offline_report(path):
    df = pd.read_csv(path, parse_dates=['offline_start', 'offline_end'])
    # Compute offline durations in hours
    df['offline_hours'] = (df['offline_end'] - df['offline_start']).dt.total_seconds() / 3600

    # Bar plot: total offline hours per device
    total_hours = df.groupby('device_id')['offline_hours'].sum().reset_index()
    plt.figure()
    total_sorted = total_hours.sort_values('offline_hours', ascending=False)
    plt.bar(total_sorted['device_id'], total_sorted['offline_hours'])
    plt.xticks(rotation=90)
    plt.xlabel('Device ID')
    plt.ylabel('Total Offline Hours')
    plt.title('Total Offline Hours per Device')
    plt.tight_layout()
    plt.savefig("plots/offline_report.png", dpi=300, bbox_inches="tight")
    # plt.show()


def duplicate_check():
    import pandas as pd
    df = pd.read_parquet("data/metadata_catalog.parquet")

    dupes_mask = df.drop(columns=['remote_file', "provider"]).duplicated(keep=False)
    duplicates = df[dupes_mask]

    # Remove #recycle folder
    df = df[df["provider"] != "#recycle"]

    # 1) create a normalized column by removing " (number)" before ".h5"
    df['base_file'] = df['remote_file'].str.replace(
        r" \(\d+\)(?=\.h5$)",  # space + "(digits)" only if followed by ".h5"
        "",  # replace with nothing
        regex=True
    )

    # 2) find all rows where that base_file occurs more than once
    dupe_groups = df.groupby('base_file').filter(lambda grp: len(grp) > 1)

    # dupe_groups now contains both the originals and their "(1)", "(2)", … copies
    print(dupe_groups[['remote_file', 'base_file']])

    copies_only = df[df['remote_file'].str.contains(r" \(\d+\)\.h5$")]
    print(copies_only)

def heatmaps():
    df = pd.read_parquet("data/metadata_catalog.parquet")
    df = df[df["provider"] != "#recycle"]
    # 1) ensure timestamps are real datetimes
    df['file_timestamp'] = pd.to_datetime(df['file_timestamp'])

    # 2) filter for interval=="Ns" and Jan+Feb 2025
    start = pd.Timestamp("2025-01-01")
    end = pd.Timestamp("2025-03-01")  # exclusive end: covers up to 2025-02-28
    mask = (
        (df['interval'] == "Mmin") &
        (df['file_timestamp'] >= start) &
        (df['file_timestamp'] <  end)
    )
    df2 = df.loc[mask].copy()

    # 3) extract a calendar date (drop the time-of-day)
    df2['date'] = df2['file_timestamp'].dt.floor('D')

    # 4) pivot to get devices ↔ dates, aggregating with mean(u1_mean)
    pivot = df2.pivot_table(
        index='device_id',
        columns='date',
        values='u1_mean',
        aggfunc='mean'
    )

    # 5) plot the heatmap
    fig, ax = plt.subplots()
    im = ax.imshow(pivot.values, aspect='auto', origin='lower')

    # label ticks
    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels([d.strftime("%Y-%m-%d") for d in pivot.columns], rotation=90)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)

    ax.set_xlabel("Date")
    ax.set_ylabel("Device ID")
    ax.set_title("Average u1_mean for interval='Ns' (Jan–Feb 2025)")

    fig.tight_layout()
    plt.savefig("plots/test.png")


def plot_data_availability_heatmap(path):
    df = pd.read_parquet("C:\\Users\\plehnen\\PycharmProjects\\data_plausability\\src\\metadata_catalog.parquet")
    df = df[df['provider'] != '#recycle']

    df['week_start'] = (
        df['file_timestamp']
        .dt.to_period('W-MON')
        .apply(lambda p: p.start_time)
    )

    availability = (
        df
        .groupby(['device_id', 'week_start'])
        .size()
        .unstack(fill_value=0)
        .sort_index(axis=1)
    )

    # Boolean: True if any files that week
    data = (availability > 0).astype(int).values
    weeks = availability.columns

    q_labels = []
    for ts in weeks:
        q = (ts.month - 1) // 3 + 1
        label = f"Q{q} {ts.year}"
        if not q_labels or q_labels[-1] != label:
            q_labels.append(label)

    n = len(weeks)
    m = len(q_labels)
    positions = np.linspace(0, n - 1, m, dtype=int)

    fig, ax = plt.subplots(figsize=(32, 20))
    cmap = mcolors.ListedColormap(['red', 'green'])
    ax.imshow(data, aspect='auto', origin='lower', cmap=cmap)

    ax.set_xticks(positions)
    ax.set_xticklabels(q_labels, rotation=90, fontsize=14)

    ax.set_yticks(range(len(availability.index)))
    ax.set_yticklabels(availability.index, fontsize=12)

    ax.set_xlabel('Quarter', fontsize=16)
    ax.set_ylabel('Device ID', fontsize=16)
    ax.set_title('Weekly Data Availability Heatmap', fontsize=20)

    plt.tight_layout()
    plt.savefig("plots/data_availability_heatmap.png", dpi=300, bbox_inches="tight")


if __name__ == '__main__':
    plot_device_summary('data/device_summary.csv')
    plot_provider_summary('data/provider_summary.csv')
    plot_gap_summary('gap_summary.csv')
    plot_file_gaps('file_gaps_10min.csv')
    plot_offline_report('offline_report.csv')
    # plot_data_availability_heatmap("metadata_catalog.parquet")
