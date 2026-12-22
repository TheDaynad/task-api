from redis import RedisError

from app.main import app


async def test_create_task(create_task):
    assert create_task["title"] == "test"
    assert create_task["description"] == "test"
    assert create_task["is_completed"] is False
    assert isinstance(create_task["id"], int)


async def test_get_tasks(client):
    response_user = await client.post("/users",json={"username":"anna","email":"test@mail.ru"})
    user_data = response_user.json()
    user_id = int(user_data["id"])
    response_tasks_one = await client.post("/tasks",json={"title":"test_1","description":"test_1","user_id":user_id})
    response_tasks_two = await client.post("/tasks",json={"title":"test_2","description":"test_2","user_id":user_id})
    response_get_tasks = await client.get("/tasks")
    data = response_get_tasks.json()
    assert response_get_tasks.status_code == 200
    assert response_tasks_one.status_code == 200
    assert response_tasks_two.status_code == 200
    assert isinstance(data, list)
    assert len(data) == 2
    assert {task["title"] for task in data} == {"test_1", "test_2"}


async def test_get_task_by_id(client,create_task):
    response_get_task = await client.get(f"/tasks/{create_task['id']}")
    data = response_get_task.json()
    assert response_get_task.status_code == 200
    assert data["id"] == create_task["id"]
    assert data["title"] == "test"
    assert data["description"] == "test"
    assert data["is_completed"] is False

async def test_get_task_by_id_not_found(client):
    response = await client.get("/tasks/999999999")
    assert response.status_code == 404
    assert response.json() == {"detail":"Task not found"}

async def test_update_task(client,create_task):
    task_id = create_task["id"]
    response_put = await client.put(f"/tasks/{task_id}",json={"title":"test_5","description":"test_5","is_completed":False})
    task_data_put = response_put.json()
    assert response_put.status_code == 200
    assert task_data_put["title"] == "test_5"
    assert task_data_put["description"] == "test_5"
    assert task_data_put["is_completed"] is False
    assert task_data_put["id"] == task_id

async def test_patch_task(client,create_task):
    task_id = create_task["id"]
    response_patch = await client.patch(f"/tasks/{task_id}",json={"is_completed":True })
    task_data_patch = response_patch.json()
    assert response_patch.status_code == 200
    assert task_data_patch["title"] == "test"
    assert task_data_patch["is_completed"] is True
    assert task_data_patch["id"] == task_id


async def test_delete_task(client,create_task):
    task_id = create_task["id"]
    response_delete = await client.delete(f"/tasks/{task_id}")
    response_check_task = await client.get(f"/tasks/{task_id}")
    data = response_check_task.json()
    assert response_check_task.status_code == 404
    assert response_delete.status_code == 200
    assert data == {"detail": "Task not found"}

async def test_get_user_tasks(client):
    response_user = await client.post("/users", json={"username": "nikita", "email": "test@mail.ru"})
    user_data = response_user.json()
    user_id = int(user_data["id"])
    response_post_task_one = await client.post("/tasks",json={"title":"test_8","description":"test_8","user_id":user_id})
    response_post_task_two = await client.post("/tasks",json={"title":"test_9","description":"test_9","user_id":user_id})
    response_get_tasks = await client.get(f"/users/{user_id}/tasks")
    data = response_get_tasks.json()
    response_get_tasks_none = await client.get("/users/9999/tasks")
    data_none = response_get_tasks_none.json()
    assert response_get_tasks.status_code == 200
    assert response_post_task_one.status_code == 200
    assert response_post_task_two.status_code == 200
    assert len(data) == 2
    assert {task["title"] for task in data} == {"test_8", "test_9"}
    assert response_get_tasks_none.status_code == 404
    assert data_none == {"detail":"User not found"}

async def test_get_users_tasks(client):
    response_user_one = await client.post("/users", json={"username": "nikita", "email": "test@mail.ru"})
    response_user_two = await client.post("/users", json={"username": "Ana", "email": "test4@mail.ru"})
    user_data_one = response_user_one.json()
    user_data_two = response_user_two.json()
    user_id_one = int(user_data_one["id"])
    user_id_two = int(user_data_two["id"])
    response_task_one_first_user = await client.post("/tasks",json={"title":"test_10","description":"test_10","user_id":user_id_one})
    response_task_two_first_user = await client.post("/tasks",json={"title":"test_11","description":"test_11","user_id":user_id_one})
    response_task_second_user = await client.post("/tasks",json={"title":"test_12","description":"test_12","user_id":user_id_two})
    response_get_tasks = await client.get(f"/users/{user_id_one}/tasks")
    data = response_get_tasks.json()
    assert response_task_one_first_user.status_code == 200
    assert response_task_two_first_user.status_code == 200
    assert response_task_second_user.status_code == 200
    assert response_get_tasks.status_code == 200
    assert len(data) == 2
    assert {task["title"] for task in data} == {"test_10", "test_11"}
    #assert all(task["user_id"] == user_id_one for task in data)

async def test_get_tasks_redis(client):
    redis = app.state.redis
    await redis.delete("tasks:list")
    response_tasks = await client.get("/tasks")
    cached_data = await redis.get("tasks:list")
    assert response_tasks.status_code == 200
    assert cached_data is not None

async def test_redis_tasks(client):
    redis = app.state.redis
    response_user = await client.post("/users", json={"username": "nikita", "email": "test@gmail.com"})
    user_data = response_user.json()
    user_id = int(user_data["id"])
    response_tasks = await client.post("/tasks", json={"title":"test_13","description":"test_13","user_id":user_id})
    await redis.set("tasks:list","[]")
    response_get = await client.get("/tasks")
    assert response_get.status_code == 200
    assert response_tasks.status_code == 200
    assert response_get.json() == []

async def test_redis_put_cache(client):
    redis = app.state.redis
    response_user = await client.post("/users", json={"username": "nikita", "email": "test@gmail.com"})
    user_data = response_user.json()
    user_id = int(user_data["id"])
    response_tasks = await client.post("/tasks", json={"title":"test_14","description":"test_14","user_id":user_id})
    response_get = await client.get("/tasks")
    task_id = response_get.json()[0]["id"]
    response_redis_get = await redis.get("tasks:list")
    response_put = await client.put(f"/tasks/{task_id}",json={"title":"test_14","description":"test_14","is_completed":True})
    assert response_put.status_code == 200
    assert response_tasks.status_code == 200
    assert response_redis_get is not None
    assert await redis.get("tasks:list") is None


async def test_redis_patch_cache(client):
    redis = app.state.redis
    response_user = await client.post("/users", json={"username": "nikita", "email": "test@gmail.com"})
    user_data = response_user.json()
    user_id = int(user_data["id"])
    response_tasks = await client.post("/tasks", json={"title":"test_15","description":"test_15","user_id":user_id})
    response_get = await client.get("/tasks")
    task_id = response_get.json()[0]["id"]
    response_redis_get = await redis.get("tasks:list")
    response_patch = await client.patch(f"/tasks/{task_id}",json={"is_completed":True})
    assert response_patch.status_code == 200
    assert response_tasks.status_code == 200
    assert response_redis_get is not None
    assert await redis.get("tasks:list") is None


async def test_redis_delete_cache(client):
    redis = app.state.redis
    response_user = await client.post("/users", json={"username": "nikita", "email": "test@gmail.com"})
    user_data = response_user.json()
    user_id = int(user_data["id"])
    response_tasks = await client.post("/tasks",json={"title": "test_16","description":"test_16","user_id": user_id})
    response_get = await client.get("/tasks")
    task_id = response_get.json()[0]["id"]
    response_redis_get = await redis.get("tasks:list")
    response_delete = await client.delete(f"/tasks/{task_id}")
    assert response_delete.status_code == 200
    assert response_tasks.status_code == 200
    assert response_redis_get is not None
    assert await redis.get("tasks:list") is None

async def test_create_task_user_not_found(client):
    response_task = await client.post("/tasks", json={"title":"test_17","description":"test_17","user_id":9999})
    assert response_task.status_code == 404
    assert response_task.json() == {"detail":"User not found"}


async def test_create_user_email_not_found(client):
    response_user = await client.post("/users",json={"username":"nikita"})
    error_data = response_user.json()["detail"]
    assert response_user.status_code == 422
    assert any(error["loc"][-1] == "email" for error in error_data)

async def test_create_user_invalid_email(client):
    response_user = await client.post("/users",json={"username": "nikita", "email": "not-an-email"})
    error_data = response_user.json()["detail"]
    assert response_user.status_code == 422
    assert any(error["loc"][-1] == "email" for error in error_data)

async def test_patch_email_invalid_email(client):
    response_user = await client.post("/users",json={"username": "nikita", "email": "test@gmail.com"})
    user_data = response_user.json()
    user_id = int(user_data["id"])
    response_patch = await client.patch(f"/users/{user_id}",json={"email":"not-an-email"})
    error_data = response_patch.json()["detail"]
    assert response_patch.status_code == 422
    assert any(error["loc"][-1] == "email" for error in error_data)

async def test_patch_data_integrity_error(client,create_user):
    user_id = int(create_user["id"])
    response_patch = await client.patch(f"/users/{user_id}",json={"email":"not-an-email"})
    response_get = await client.get(f"/users/{user_id}")
    assert response_patch.status_code == 422
    assert response_get.status_code == 200
    assert response_get.json()["email"] == "test@gmail.com"


async def test_get_tasks_redis_error(client,create_task,monkeypatch):
    async def broken_get(key):
        raise RedisError("Redis unavailable")

    monkeypatch.setattr(app.state.redis, "get", broken_get)

    response_get = await client.get("/tasks")

    assert response_get.status_code == 200
    assert create_task in response_get.json()


async def test_get_tasks_redis_error_cache(client,create_task,monkeypatch):
    async def broken_setex(key, time, value):
        raise RedisError("Redis unavailable")

    monkeypatch.setattr(app.state.redis, "setex", broken_setex)

    response_get = await client.get("/tasks")

    assert response_get.status_code == 200
    assert create_task in response_get.json()

async def test_delete_tasks_redis_error(client,create_user,monkeypatch):
    async def broken_delete(*keys):
        raise RedisError("Redis unavailable")
    monkeypatch.setattr(app.state.redis, "delete", broken_delete)
    response_post = await client.post("/tasks",json={"title":"test","description":"test","user_id":create_user["id"]})
    assert response_post.status_code == 200