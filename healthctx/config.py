import os
from dataclasses import dataclass
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent


def project_root():
    """Folder holding .env and database/.

    In a checkout (also pip install -e) that is the repo. After a plain pip install the
    package lives in site-packages, where data must not go: then HEALTHCTX_HOME or the cwd.
    """
    if os.getenv("HEALTHCTX_HOME"):
        return Path(os.environ["HEALTHCTX_HOME"])
    if (SOURCE_ROOT / "pyproject.toml").exists():
        return SOURCE_ROOT
    return Path.cwd()


def _load_dotenv(root):
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(root / ".env")


def _env(name, default):
    # .env.example ships empty values; an empty variable means "use the default", not "use ''".
    return os.getenv(name) or default


@dataclass
class Settings:
    database_url: str
    raw_dir: Path
    context_dir: Path
    journal_csv: Path
    medical_dir: Path
    sports_file: Path
    polar_access_token: str = ""
    confidential_dir: Path | None = None
    gdrive_folder_id: str = ""
    gdrive_client_id: str = ""
    gdrive_client_secret: str = ""
    gdrive_refresh_token: str = ""

    @classmethod
    def from_env(cls):
        root = project_root()
        _load_dotenv(root)
        private = root / "database" / "private"
        confidential = root / "database" / "confidential"
        return cls(
            database_url=_env("DATABASE_URL", f"sqlite:///{private / 'health.db'}"),
            raw_dir=Path(_env("HEALTH_RAW_DIR", private / "raw")),
            context_dir=Path(_env("HEALTH_CONTEXT_DIR", private / "context")),
            journal_csv=Path(_env("HEALTH_JOURNAL_CSV", confidential / "journal" / "log.csv")),
            medical_dir=Path(_env("HEALTH_MEDICAL_DIR", confidential / "medical")),
            sports_file=Path(_env("HEALTH_SPORTS_FILE", root / "sports.json")),
            polar_access_token=_env("POLAR_ACCESS_TOKEN", ""),
            confidential_dir=confidential,
            gdrive_folder_id=_env("GDRIVE_FOLDER_ID", ""),
            gdrive_client_id=_env("GDRIVE_CLIENT_ID", ""),
            gdrive_client_secret=_env("GDRIVE_CLIENT_SECRET", ""),
            gdrive_refresh_token=_env("GDRIVE_REFRESH_TOKEN", ""),
        )
