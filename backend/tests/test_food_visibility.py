import pytest

from app.auth.models import User
from app.common.exceptions import NotFoundException
from app.common.security import hash_password
from app.foods.models import FoodItem
from app.foods.service import get_food_by_id


async def _user(db, email: str) -> User:
    user = User(email=email, hashed_password=hash_password("password123"), full_name="U")
    db.add(user)
    await db.flush()
    return user


async def test_custom_food_is_private_to_its_owner(db):
    ana = await _user(db, "ana@example.com")
    beto = await _user(db, "beto@example.com")
    private = FoodItem(name="Receta de Ana", kcal_per_100g=100, created_by=ana.id)
    shared = FoodItem(name="Arroz global", kcal_per_100g=130, created_by=None)
    db.add_all([private, shared])
    await db.commit()

    assert (await get_food_by_id(db, private.id, ana.id)) is not None
    assert (await get_food_by_id(db, shared.id, beto.id)) is not None

    with pytest.raises(NotFoundException):
        await get_food_by_id(db, private.id, beto.id)
