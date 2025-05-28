# Quirinus Control Data Plausability Check

A Python pipeline to download, parse, and analyze `.h5` logs from our SFTP NAS, building metadata catalogs with summaries and checks.

## Features

- Connects to our SFTP server and lists `.h5` files (recursively).
- Parses filenames and extracts metadata (interval, device ID, timestamp, measurement ID).
- Reads HDF5 files into pandas DataFrames and computes time and numeric statistics.
- Incrementally builds a catalog in Parquet format, snapshots periodically.
- Generates provider/device summaries, gap detection, and offline reports.

## Configuration
You need the NASHandler class from the log_converter repo found in nas_handler.py. Attach log_converter to PyCharm and it should work just fine.

Also make sure you have a working ssh-key

Edit src/qc_data_plausability/config.py:

SFTP_HOST, SFTP_PORT, SFTP_USERNAME

PRIVATE_KEY_PATH, PRIVATE_KEY_PASSWORD

REMOTE_FOLDER, CATALOG_PATH, SNAPSHOT_INTERVAL
