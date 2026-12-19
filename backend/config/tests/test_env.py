from pathlib import Path

import pytest
from django.core.exceptions import ImproperlyConfigured

from config import env

CLOUD_URL = "postgresql://app_user:p%40ss%2Fw0rd@db.example.test/readingdb?sslmode=require"


class TestLoadDotenv:
    def test_sets_values_and_ignores_comments_and_blank_lines(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("ALPHA", raising=False)
        monkeypatch.delenv("BETA", raising=False)
        monkeypatch.delenv("GAMMA", raising=False)
        dotenv = tmp_path / ".env"
        dotenv.write_text(
            "# a comment\n\nALPHA=one\nexport BETA = \"two words\"\nGAMMA='3'\nno-equals-line\n",
            encoding="utf-8",
        )

        env.load_dotenv(dotenv)

        assert (
            env.require("ALPHA"),
            env.require("BETA"),
            env.require("GAMMA"),
        ) == ("one", "two words", "3")

    def test_does_not_override_a_real_environment_variable(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("ALPHA", "from-environment")
        dotenv = tmp_path / ".env"
        dotenv.write_text("ALPHA=from-file\n", encoding="utf-8")

        env.load_dotenv(dotenv)

        assert env.require("ALPHA") == "from-environment"

    def test_missing_file_is_a_no_op(self, tmp_path: Path) -> None:
        env.load_dotenv(tmp_path / "does-not-exist.env")


class TestRequireAndLists:
    def test_missing_or_blank_variable_raises_and_names_it(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("NOT_SET_ANYWHERE", raising=False)
        monkeypatch.setenv("BLANK_VALUE", "   ")

        with pytest.raises(ImproperlyConfigured, match="NOT_SET_ANYWHERE"):
            env.require("NOT_SET_ANYWHERE")
        with pytest.raises(ImproperlyConfigured, match="BLANK_VALUE"):
            env.require("BLANK_VALUE")

    def test_get_list_splits_trims_and_drops_empty_items(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HOSTS", " a.example , ,b.example,")

        assert env.get_list("HOSTS") == ["a.example", "b.example"]

    def test_get_list_is_empty_when_unset(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("HOSTS", raising=False)

        assert env.get_list("HOSTS") == []


class TestParseDatabaseUrl:
    def test_parses_a_cloud_url_and_decodes_credentials(self) -> None:
        config = env.parse_database_url(CLOUD_URL)

        assert config["ENGINE"] == "django.db.backends.postgresql"
        assert (config["NAME"], config["USER"], config["PASSWORD"]) == (
            "readingdb",
            "app_user",
            "p@ss/w0rd",
        )
        assert config["HOST"] == "db.example.test"
        assert config["OPTIONS"] == {"sslmode": "require", "connect_timeout": 10}
        assert config["CONN_MAX_AGE"] == 0
        assert config["DISABLE_SERVER_SIDE_CURSORS"] is True

    def test_local_host_does_not_need_ssl_and_keeps_the_port(self) -> None:
        config = env.parse_database_url("postgres://postgres:secret@127.0.0.1:55432/postgres")

        assert (config["HOST"], config["PORT"]) == ("127.0.0.1", "55432")
        assert "sslmode" not in config["OPTIONS"]

    @pytest.mark.parametrize(
        "url",
        [
            "mysql://u:p@db.example.test/x?sslmode=require",
            "postgresql:///readingdb",
            "postgresql://u:p@db.example.test",
            "postgresql://u:p@db.example.test:notaport/x?sslmode=require",
            "postgresql://u:p@db.example.test/x",
            "postgresql://u:p@db.example.test/x?sslmode=disable",
            "postgresql://u:p@db.example.test/x?sslmode=require&application_name=x",
        ],
    )
    def test_rejects_unsafe_or_malformed_urls_without_leaking_the_password(self, url: str) -> None:
        with pytest.raises(ImproperlyConfigured) as error:
            env.parse_database_url(url)

        assert "u:p" not in str(error.value)
        assert "DATABASE_URL" in str(error.value)


class TestAssertSafeTestDatabase:
    LOCAL = "postgres://postgres:throwaway@127.0.0.1:55432/postgres"

    def test_accepts_a_local_url_different_from_the_main_database(self) -> None:
        config = env.assert_safe_test_database(self.LOCAL, CLOUD_URL)

        assert config["HOST"] == "127.0.0.1"

    def test_accepts_when_no_main_database_is_configured(self) -> None:
        assert env.assert_safe_test_database(self.LOCAL, None)["PORT"] == "55432"
        assert env.assert_safe_test_database(self.LOCAL, "  ")["PORT"] == "55432"

    def test_refuses_a_remote_host(self) -> None:
        with pytest.raises(ImproperlyConfigured, match="localhost"):
            env.assert_safe_test_database(CLOUD_URL, None)

    def test_refuses_the_same_database_as_the_application(self) -> None:
        with pytest.raises(ImproperlyConfigured, match="must differ"):
            env.assert_safe_test_database(self.LOCAL, self.LOCAL)
