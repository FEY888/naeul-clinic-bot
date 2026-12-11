from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_chat_page_returns_html():
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "나을한의원 안내 도우미" in response.text
