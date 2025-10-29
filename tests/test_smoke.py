import pytest


@pytest.mark.parametrize("data,status_code,json_output",
                         [({"name": "Surya Light",
                            "brand": "Surya"}, 200, {
                               "name": "Surya Light",
                               "brand": "Surya"}),
                          ({"name": "Shikhar",
                            "brand": "Shikhar"}, 200, {
                               "name": "Shikhar",
                               "brand": "Shikhar"})
                          ])
def test_smoke_post_should_save_smoke(client, data, status_code, json_output):
    response = client.post("/api/smokes", json=data)
    assert response.status_code == status_code
    assert response.json == json_output


def test_smoke_get_should_return_save_smokes(client):
    body = {
        "name": "Surya Light",
        "brand": "Surya"
    }
    client.post("/api/smokes", json=body)
    response = client.get("/api/smokes")
    assert response.json == [body]
