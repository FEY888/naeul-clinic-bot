from app.config import Settings


def test_database_url_is_built_from_postgres_settings():
    settings = Settings(
        _env_file=None,
        postgres_user="tester",
        postgres_password="p@ss/word",
        postgres_db="test_db",
        openai_api_key="test-key",
    )

    assert settings.database_url == (
        "postgresql+psycopg://tester:p%40ss%2Fword@localhost:5470/test_db"
    )
