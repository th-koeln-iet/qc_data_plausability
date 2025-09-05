import os
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
# Pipeline configuration (can be overridden by environment variables)
CONFIG = {
    'sftp_host': os.getenv('SFTP_HOST', '139.6.94.20'),
    'sftp_port': int(os.getenv('SFTP_PORT', 22)),
    'sftp_username': os.getenv('SFTP_USERNAME', 'PLehnen'),
    'private_key_path': os.getenv('PRIVATE_KEY_PATH', os.path.expanduser('~/.ssh/Plehnen_ed25519')),
    'private_key_password': os.getenv('PRIVATE_KEY_PASSWORD', 'QC2024'),
    'remote_folder': os.getenv('REMOTE_FOLDER', '/Messdaten'),
    'catalog_path': os.path.join(BASE_DIR, 'data', 'metadata_catalog.parquet'),
    'stats_folder': os.path.join(BASE_DIR, 'data', 'stats'),
    'snapshot_interval': int(os.getenv('SNAPSHOT_INTERVAL', 500)),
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

