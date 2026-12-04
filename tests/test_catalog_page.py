from app.core import create_app


def test_catalog_page_renders():
    app = create_app()
    client = app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert "Catálogo".encode() in response.data

def test_catalog_page_accepts_price_ascending():
    app = create_app()
    client = app.test_client()

    response = client.get("/?order=price_asc")

    assert response.status_code == 200
    assert b"Menor pre\xc3\xa7o" in response.data


def test_catalog_page_accepts_price_descending():
    app = create_app()
    client = app.test_client()

    response = client.get("/?order=price_desc")

    assert response.status_code == 200
    assert b"Maior pre\xc3\xa7o" in response.data