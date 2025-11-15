import os
from typing import Optional

class Settings:
    def __init__(self):
        self.database_url: str = os.environ.get(
            'DATABASE_URL',
            'postgresql://cipra_user:cipra_pass@localhost:5432/cipra_db'
        )
        self.db_host: str = os.environ.get('DB_HOST', 'localhost')
        self.db_name: str = os.environ.get('POSTGRES_DB', 'cipra_db')
        self.db_user: str = os.environ.get('POSTGRES_USER', 'cipra_user')
        self.db_password: str = os.environ.get('POSTGRES_PASSWORD', 'cipra_pass')

settings = Settings()
