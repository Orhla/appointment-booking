import uuid
import pytest

from app.models.user import Role


def new_service_payload(**overrides) -> dict:
    return {
        "name": f"Услуга-{uuid.uuid4().hex[:8]}",
        "duration_min": 60,
        "price": 2000,
        **overrides,
    }


async def test_create_and_list_via_api(make_auth_client):
    auth_client, _ = await make_auth_client(Role.admin)
    payload = new_service_payload(name=f"Стрижка-{uuid.uuid4().hex[:6]}")

    response = await auth_client.post("/services/", json=payload)
    assert response.status_code == 201
    created = response.json()
    assert created == {
        "id": created["id"],
        "name": payload["name"],
        "duration_min": 60,
        "price": "2000.00",
    }

    response = await auth_client.get("/services/")
    assert response.status_code == 200
    assert created in response.json()


@pytest.mark.parametrize(
    "role, expected_status",
    [
        (None, 401),
        (Role.client, 403),
        (Role.master, 201),
        (Role.admin, 201),
    ],
)
async def test_create_service_access_by_role(
    role, expected_status, client, make_auth_client
):
    http = client if role is None else (await make_auth_client(role))[0]

    response = await http.post("/services/", json=new_service_payload())

    assert response.status_code == expected_status


async def test_created_service_is_visible_to_any_logged_in_user(
    make_auth_client,
):
    master, _ = await make_auth_client(Role.master)
    client_user, _ = await make_auth_client(Role.client)
    payload = new_service_payload()

    created = (await master.post("/services/", json=payload)).json()
    assert set(created) == {"id", "name", "duration_min", "price"}
    assert created["name"] == payload["name"]

    response = await client_user.get("/services/")

    assert response.status_code == 200
    assert created in response.json()


async def test_public_services_need_no_auth_and_hide_internal_fields(
    client, make_auth_client
):
    master, _ = await make_auth_client(Role.master)
    payload = new_service_payload()
    await master.post("/services/", json=payload)

    response = await client.get("/services/public")  # без cookie

    assert response.status_code == 200
    mine = [s for s in response.json() if s["name"] == payload["name"]]
    assert mine == [{"name": payload["name"], "duration_min": 60}]


async def test_list_services_requires_auth(client):
    response = await client.get("/services/")
    assert response.status_code == 401


@pytest.mark.parametrize(
    "bad_payload",
    [
        new_service_payload(name=""),
        new_service_payload(name="   "),
        new_service_payload(duration_min=0),
        new_service_payload(duration_min=-15),
        new_service_payload(price=-100),
        new_service_payload(price="100.123"),
    ],
)
async def test_create_service_validation(make_auth_client, bad_payload):
    admin, _ = await make_auth_client(Role.admin)

    response = await admin.post("/services/", json=bad_payload)

    assert response.status_code == 422


async def test_forbidden_create_does_not_create_service(make_auth_client):
    client_user, _ = await make_auth_client(Role.client)
    payload = new_service_payload()

    create_response = await client_user.post("/services/", json=payload)
    assert create_response.status_code == 403

    list_response = await client_user.get("/services/")
    assert list_response.status_code == 200
    created_names = [s["name"] for s in list_response.json()]
    assert payload["name"] not in created_names
