from datetime import date, time, timedelta

from sqlalchemy import func, select

from app.auth.models import RefreshToken, User
from app.auth.service import delete_user_account
from app.common.exceptions import NotFoundException
from app.common.security import hash_password, utcnow
from app.foods.models import FoodItem, UserFavorite
from app.foods.service import get_food_by_id
from app.meals.models import Meal, MealItem
from app.workouts.models import Workout


async def _count(db, stmt) -> int:
    return (await db.execute(stmt)).scalar() or 0


async def _seed(db):
    glob = FoodItem(name="Arroz global", kcal_per_100g=130, created_by=None)
    ana = User(email="ana@example.com", hashed_password=hash_password("password123"), full_name="Ana")
    beto = User(email="beto@example.com", hashed_password=hash_password("password123"), full_name="Beto")
    db.add_all([glob, ana, beto])
    await db.flush()

    used_by_ana = FoodItem(name="Ana-receta-usada", kcal_per_100g=100, created_by=ana.id)
    unused_by_ana = FoodItem(name="Ana-receta-sin-uso", kcal_per_100g=100, created_by=ana.id)
    referenced_by_beto = FoodItem(name="Ana-receta-usada-por-Beto", kcal_per_100g=100, created_by=ana.id)
    db.add_all([used_by_ana, unused_by_ana, referenced_by_beto])
    await db.flush()

    meal_ana = Meal(user_id=ana.id, meal_type="lunch", date=date.today())
    db.add(meal_ana)
    await db.flush()
    db.add(MealItem(meal_id=meal_ana.id, food_item_id=used_by_ana.id, quantity_grams=100, kcal_total=100))
    db.add(UserFavorite(user_id=ana.id, food_item_id=unused_by_ana.id))
    db.add(Workout(
        user_id=ana.id, discipline="running", duration_min=30, intensity="medium",
        workout_time=time(7, 0), date=date.today(), calories_burned=250,
    ))
    db.add(RefreshToken(jti="jti-ana", user_id=ana.id, expires_at=utcnow() + timedelta(days=1)))

    meal_beto = Meal(user_id=beto.id, meal_type="dinner", date=date.today())
    db.add(meal_beto)
    await db.flush()
    db.add(MealItem(meal_id=meal_beto.id, food_item_id=referenced_by_beto.id, quantity_grams=100, kcal_total=100))
    db.add(MealItem(meal_id=meal_beto.id, food_item_id=glob.id, quantity_grams=100, kcal_total=130))
    db.add(UserFavorite(user_id=beto.id, food_item_id=referenced_by_beto.id))
    await db.commit()

    return {
        "glob": glob.id, "ana": ana.id, "beto": beto.id,
        "used": used_by_ana.id, "unused": unused_by_ana.id,
        "shared_ref": referenced_by_beto.id, "meal_beto": meal_beto.id,
    }


async def test_deleting_account_removes_owned_rows_and_private_foods(db):
    ids = await _seed(db)
    ana = await db.get(User, ids["ana"])

    await delete_user_account(db, ana)

    assert await db.get(User, ids["ana"]) is None
    assert await db.get(User, ids["beto"]) is not None
    for model, column in ((Meal, Meal.user_id), (UserFavorite, UserFavorite.user_id),
                          (Workout, Workout.user_id), (RefreshToken, RefreshToken.user_id)):
        assert await _count(db, select(func.count()).select_from(model).where(column == ids["ana"])) == 0

    assert await db.get(FoodItem, ids["used"]) is None, "food referenced only by the deleted user must be removed"
    assert await db.get(FoodItem, ids["unused"]) is None, "unreferenced private food must be removed"
    assert await db.get(FoodItem, ids["glob"]) is not None, "shared catalog food must survive"


async def test_food_still_referenced_by_another_user_is_detached_not_deleted(db):
    ids = await _seed(db)
    ana = await db.get(User, ids["ana"])

    await delete_user_account(db, ana)

    shared = await db.get(FoodItem, ids["shared_ref"])
    assert shared is not None
    assert shared.created_by is None
    assert await _count(db, select(func.count()).select_from(MealItem).where(MealItem.meal_id == ids["meal_beto"])) == 2
    assert await _count(db, select(func.count()).select_from(UserFavorite).where(UserFavorite.user_id == ids["beto"])) == 1


async def test_deleted_private_foods_are_no_longer_reachable_by_other_users(db):
    ids = await _seed(db)
    ana = await db.get(User, ids["ana"])

    await delete_user_account(db, ana)

    for food_id in (ids["used"], ids["unused"]):
        try:
            await get_food_by_id(db, food_id, ids["beto"])
        except NotFoundException:
            continue
        raise AssertionError(f"deleted private food {food_id} is still visible to another user")
