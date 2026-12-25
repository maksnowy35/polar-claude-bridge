import os
import unittest
from pathlib import Path
from unittest import mock

from healthctx import config


class ProjectRootTest(unittest.TestCase):
    def test_checkout_uses_the_repo(self):
        with mock.patch.dict(os.environ, {"HEALTHCTX_HOME": ""}):
            self.assertEqual(config.project_root(), config.SOURCE_ROOT)

    def test_env_variable_wins(self):
        with mock.patch.dict(os.environ, {"HEALTHCTX_HOME": "/srv/health"}):
            self.assertEqual(config.project_root(), Path("/srv/health"))

    def test_installed_package_falls_back_to_cwd(self):
        with mock.patch.dict(os.environ, {"HEALTHCTX_HOME": ""}), \
                mock.patch.object(config, "SOURCE_ROOT", Path("/usr/lib/python3/site-packages")):
            self.assertEqual(config.project_root(), Path.cwd())

    def test_default_paths_follow_the_root(self):
        with mock.patch.dict(os.environ, {"HEALTHCTX_HOME": "/srv/health", "DATABASE_URL": "",
                                          "HEALTH_RAW_DIR": "", "HEALTH_JOURNAL_CSV": ""}):
            settings = config.Settings.from_env()
        self.assertEqual(settings.raw_dir, Path("/srv/health/database/private/raw"))
        self.assertEqual(settings.database_url, "sqlite:////srv/health/database/private/health.db")


if __name__ == "__main__":
    unittest.main()
