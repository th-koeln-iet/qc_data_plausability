import os

# Pipeline configuration (can be overridden by environment variables)
CONFIG = {
    'sftp_host': os.getenv('SFTP_HOST', '<SFTP-IP>'),
    'sftp_port': int(os.getenv('SFTP_PORT', '<PORT>')),
    'sftp_username': os.getenv('SFTP_USERNAME', '<USERNAME>'),
    'private_key_path': os.getenv('PRIVATE_KEY_PATH', os.path.expanduser('~/<PATH_TO_SSH>')),
    'private_key_password': os.getenv('PRIVATE_KEY_PASSWORD', '<PASSWORD>'),
    'remote_folder': os.getenv('REMOTE_FOLDER', '/Messdaten'),
    'catalog_path': os.getenv('CATALOG_PATH', 'metadata_catalog.parquet'),
    'snapshot_interval': int(os.getenv('SNAPSHOT_INTERVAL', 1000)),
}

DEFAULT_TARGET_DICT = {
            'Stadtwerke': 'Stadtwerke unbekannt',
            'Standort': 'Messstandort',
            'Messgerät': 'Messgerät1'
        }

FOLDER_MATCHING = {
            'RNG': ['Stadtwerke', None, None],
            'Stadtwerke Bühl': ['Stadtwerke', 'Standort', None, None, None, None],
            'SW_Bühl': ['Stadtwerke', 'Standort', None, None, None, None],
            'Stadtwerke Brühl': ['Stadtwerke', 'Messgerät', None, None, None, None, None],
            'Leitungspartner': ['Stadtwerke', None, None, None, None],
            'RWE': ['Stadtwerke', 'Standort'],
            'BEW': ['Stadtwerke', None]
        }
