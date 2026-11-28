import pytest

from helpers import register_and_login


def test_create_task(client):
  headers = register_and_login(client, "alice@example.com", "qwerty123")

  response = client.post(
      "/tasks",
      json={"title": "Купить молоко", "done": False},
      headers=headers,
  )

  assert response.status_code == 201
  body = response.json()
  assert body["id"] > 0
  assert body["title"] == "Купить молоко"
  assert body["done"] is False


def test_user_cannot_see_other_users_tasks(client):
  bob = register_and_login(client, "bob@example.com", "qwerty123")
  client.post("/tasks", json={"title": "Bob's secret"}, headers=bob)

  alice = register_and_login(client, "alice@example.com", "qwerty123")
  response = client.get("/tasks", headers=alice)

  assert response.status_code == 200
  assert response.json() == []


import pytest


@pytest.mark.parametrize("done,expected_count", [(True, 1), (False, 1)])
def test_list_tasks_filter_by_done(client, done, expected_count):
    headers = register_and_login(client, "alice@example.com", "qwerty123")

    client.post("/tasks", json={"title": "Готово", "done": True}, headers=headers)
    client.post("/tasks", json={"title": "В процессе", "done": False}, headers=headers)

    response = client.get("/tasks", params={"done": done}, headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == expected_count

def test_get_task(client):

  headers = register_and_login(client, "alice@example.com", "qwerty123")
  # 1. Создаём задачу
  create_response = client.post(
      "/tasks",
      json={"title": "Новая задача", "done": False},
      headers=headers,
  )
  assert create_response.status_code == 201
  task_id = create_response.json()["id"]

  # 2. Получаем задачу по ID
  get_response = client.get(
      f"/tasks/{task_id}",
      headers=headers,
  )
  assert get_response.status_code == 200

  data = get_response.json()
  assert data["id"] == task_id
  assert data["title"] == "Новая задача"
  assert data["done"] is False


def test_patch_task_update_title(client):
    headers = register_and_login(client, "alice@example.com", "qwerty123")

    # Создаём задачу
    create_response = client.post(
        "/tasks",
        json={"title": "Старый заголовок", "done": False},
        headers=headers,
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Обновляем заголовок
    patch_response = client.patch(
        f"/tasks/{task_id}",
        json={"title": "Новый заголовок"},
        headers=headers,
    )
    assert patch_response.status_code == 200

    data = patch_response.json()
    assert data["title"] == "Новый заголовок"
    assert data["done"] is False
    assert data["id"] == task_id


def test_patch_task_update_done(client):
    headers = register_and_login(client, "alice@example.com", "qwerty123")

    create_response = client.post(
        "/tasks",
        json={"title": "Задача", "done": False},
        headers=headers,
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    patch_response = client.patch(
        f"/tasks/{task_id}",
        json={"done": True},
        headers=headers,
    )
    assert patch_response.status_code == 200

    data = patch_response.json()
    assert data["done"] is True
    assert data["title"] == "Задача"


def test_delete_task(client):
    headers = register_and_login(client, "alice@example.com", "qwerty123")

    # Создаём задачу
    create_response = client.post(
        "/tasks",
        json={"title": "Удаляемая задача", "done": False},
        headers=headers,
    )
    assert create_response.status_code == 201
    task_id = create_response.json()["id"]

    # Удаляем задачу
    delete_response = client.delete(
        f"/tasks/{task_id}",
        headers=headers,
    )
    assert delete_response.status_code == 204

    # Проверяем, что задача больше не доступна
    get_response = client.get(
        f"/tasks/{task_id}",
        headers=headers,
    )
    assert get_response.status_code == 404


