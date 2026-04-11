import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.models import ItemCreate
from tests.utils.item import create_random_item
from tests.utils.user import create_random_user


def test_create_item(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"title": "Foo", "description": "Fighters"}
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == data["title"]
    assert content["description"] == data["description"]
    assert "id" in content
    assert "owner_id" in content


def test_read_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == item.title
    assert content["description"] == item.description
    assert content["id"] == str(item.id)
    assert content["owner_id"] == str(item.owner_id)


def test_read_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_read_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_read_items(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    create_random_item(db)
    create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content["data"]) >= 2


def test_update_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == data["title"]
    assert content["description"] == data["description"]
    assert content["id"] == str(item.id)
    assert content["owner_id"] == str(item.owner_id)


def test_update_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_update_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
        json=data,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_delete_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.delete(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["message"] == "Item deleted successfully"


def test_delete_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.delete(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_delete_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.delete(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_search_items_by_title_exact_match(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    user = create_random_user(db)
    crud.create_item(
        session=db,
        item_in=ItemCreate(title="TestSearchItem123", description="test"),
        owner_id=user.id,
    )
    crud.create_item(
        session=db,
        item_in=ItemCreate(title="OtherItem", description="other"),
        owner_id=user.id,
    )
    
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "TestSearchItem123"},
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content["data"]) == 1
    assert content["data"][0]["title"] == "TestSearchItem123"
    assert content["count"] == 1


def test_search_items_by_title_partial_match(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    user = create_random_user(db)
    crud.create_item(
        session=db,
        item_in=ItemCreate(title="Apple iPhone 15", description="phone"),
        owner_id=user.id,
    )
    crud.create_item(
        session=db,
        item_in=ItemCreate(title="Apple MacBook Pro", description="laptop"),
        owner_id=user.id,
    )
    crud.create_item(
        session=db,
        item_in=ItemCreate(title="Samsung Galaxy", description="phone"),
        owner_id=user.id,
    )
    
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "Apple"},
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content["data"]) == 2
    assert content["count"] == 2
    titles = [item["title"] for item in content["data"]]
    assert "Apple iPhone 15" in titles
    assert "Apple MacBook Pro" in titles


def test_search_items_by_title_case_insensitive(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    user = create_random_user(db)
    crud.create_item(
        session=db,
        item_in=ItemCreate(title="MixedCaseTitle", description="test"),
        owner_id=user.id,
    )
    
    # Test with lowercase
    response1 = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "mixedcasetitle"},
    )
    assert response1.status_code == 200
    content1 = response1.json()
    assert len(content1["data"]) == 1
    assert content1["count"] == 1
    
    # Test with uppercase
    response2 = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "MIXEDCASETITLE"},
    )
    assert response2.status_code == 200
    content2 = response2.json()
    assert len(content2["data"]) == 1
    assert content2["count"] == 1
    
    # Test with mixed case
    response3 = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "MiXeDcAsE"},
    )
    assert response3.status_code == 200
    content3 = response3.json()
    assert len(content3["data"]) == 1
    assert content3["count"] == 1


def test_search_items_by_title_no_match(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    user = create_random_user(db)
    crud.create_item(
        session=db,
        item_in=ItemCreate(title="ExistingItem", description="test"),
        owner_id=user.id,
    )
    
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "NonExistentItem123456"},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["data"] == []
    assert content["count"] == 0


def test_search_items_without_title_param_returns_all(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    create_random_item(db)
    create_random_item(db)
    
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content["data"]) >= 2
    assert content["count"] >= 2


def test_search_items_with_pagination(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    user = create_random_user(db)
    for i in range(5):
        crud.create_item(
            session=db,
            item_in=ItemCreate(title=f"SearchableItem{i}", description=f"desc{i}"),
            owner_id=user.id,
        )
    
    # First page: skip=0, limit=2
    response1 = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "SearchableItem", "skip": 0, "limit": 2},
    )
    assert response1.status_code == 200
    content1 = response1.json()
    assert len(content1["data"]) == 2
    assert content1["count"] == 5  # Total count should be 5, not just page size
    
    # Second page: skip=2, limit=2
    response2 = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "SearchableItem", "skip": 2, "limit": 2},
    )
    assert response2.status_code == 200
    content2 = response2.json()
    assert len(content2["data"]) == 2
    assert content2["count"] == 5  # Total count should still be 5
    
    # Third page: skip=4, limit=2
    response3 = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"title": "SearchableItem", "skip": 4, "limit": 2},
    )
    assert response3.status_code == 200
    content3 = response3.json()
    assert len(content3["data"]) == 1  # Only one item left
    assert content3["count"] == 5  # Total count should still be 5


def test_search_items_by_title_normal_user(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    # Normal user fixture should have a corresponding user in DB with some items
    # Let's check what normal_user_token_headers is associated with
    from tests.utils.utils import random_lower_string
    
    # Create items using the normal user's context (via their token headers)
    # First, let's create an item directly and verify permissions
    
    # Actually, a simpler approach: use the existing normal_user_token_headers fixture
    # and verify that when we search, we don't see other users' items
    
    # Create another user with an item that has a similar title
    other_user = create_random_user(db)
    other_item = crud.create_item(
        session=db,
        item_in=ItemCreate(title="UniqueOtherUserItemXYZ", description="owned by other user"),
        owner_id=other_user.id,
    )
    
    # Verify that normal user cannot see other user's item when searching
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=normal_user_token_headers,
        params={"title": "UniqueOtherUserItemXYZ"},
    )
    assert response.status_code == 200
    content = response.json()
    assert content["data"] == []
    assert content["count"] == 0
