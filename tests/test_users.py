from sqlalchemy import select

from app.models.user import User


async def test_create_user(client):
    response = await client.post("/users", json={"username": "john", "email": "test@example.com"})
    data = response.json()
    assert response.status_code == 200
    assert data["username"] == "john"
    assert data["email"] == "test@example.com"
    assert data["is_active"] == True
    assert isinstance(data["id"], int)



async def test_create_user_email(client,db_session):
    response = await client.post("/users", json={"username": "john"})
    data = response.json()
    result = await db_session.execute(select(User).where(User.username == "john"))
    assert response.status_code == 422
    assert data["detail"][0]["loc"] == ["body", "email"]
    assert result.scalar_one_or_none() is None


async def test_get_users(client):
    response_1 = await client.post("/users",json={"username": "leo", "email": "leo@example.com"})
    response_2 = await client.post("/users",json={"username": "nikita", "email": "nikita@example.com"})
    response_get = await client.get("/users")

    data = response_get.json()
    assert response_1.status_code == 200
    assert response_2.status_code == 200
    assert response_get.status_code == 200
    assert len(data) == 2
    assert {user["username"] for user in data} == {"leo", "nikita"}

async def test_get_user_by_id(client):
    response = await client.post("/users",json={"username": "leonardo", "email": "test@example.com"})
    user_data = response.json()
    user_id = user_data["id"]
    response_get = await client.get(f"/users/{user_id}")
    data = response_get.json()
    assert response.status_code == 200
    assert response_get.status_code == 200
    assert data["username"] == "leonardo"
    assert data["email"] == "test@example.com"
    assert data["id"] == user_id


async def test_get_user_by_id_not_found(client):
    user_id = 9999999

    response = await client.get(f"/users/{user_id}")
    data = response.json()

    print(data)

    assert response.status_code == 404
    assert data["detail"] == "User not found"



async def test_update_user(client):
    response = await client.post("/users", json={"username": "anastasija", "email": "test2@example.com"})
    user_data = response.json()
    user_id = user_data["id"]
    response_put = await client.put(f"/users/{user_id}", json={"username": "Nastja", "email": "TEST@mail.ru", "is_active": False})
    data = response_put.json()
    assert response.status_code == 200
    assert response_put.status_code == 200
    assert data["username"] == "Nastja"
    assert data["email"] == "TEST@mail.ru"
    assert data["is_active"] == False
    assert data["id"] == user_id



async def test_patch_user(client):
    response = await client.post("/users",json={"username":"PAlina","email":"polina@mail.ru"})
    user_data = response.json()
    user_id = user_data["id"]
    response_patch = await client.patch(f"/users/{user_id}",json={"username":"Polina"})
    data = response_patch.json()
    assert response.status_code == 200
    assert response_patch.status_code == 200
    assert data["username"] == "Polina"
    assert data["email"] == "polina@mail.ru"
    assert data["is_active"] == True
    assert data["id"] == user_id

async def test_delete_user(client):
    response = await client.post("/users",json={"username":"Anton","email":"Anton@gmail.com"})
    user_data = response.json()
    user_id = user_data["id"]
    response_delete = await client.delete(f"/users/{user_id}")
    response_get = await client.get(f"/users/{user_id}")
    data = response_get.json()
    assert response_delete.status_code == 200
    assert response.status_code == 200
    assert response_get.status_code == 404
    assert data["detail"] == "User not found"