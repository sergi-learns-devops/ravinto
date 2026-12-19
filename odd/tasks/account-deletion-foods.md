# account-deletion-foods

Account deletion must not expose the deleted user's private custom foods to every other user: `delete_user_account` detaches them (`created_by = NULL`) instead of removing them, and the food search/fetch filter treats `created_by IS NULL` as a global food.

## Specs

- S1: «si, sigue con el bug» — the referenced pending finding: «`delete_user_account` publica los alimentos privados de la cuenta borrada (`created_by = NULL` → visibles para todos). Es el bug más serio que sigue abierto.»
- S2 (derived requirement, stated in the same investigation): `min`-scope behavior — the user's own custom foods must disappear with the account, while any custom food still referenced by another user's meal item or favorite must keep those rows intact.

## Tasks

- T1 (S1, S2) — delete the account's custom foods instead of detaching them; detach only foods still referenced by another user's `meal_items` or `user_favorites`; inline; commit: pending

## Log

- L1: «si, sigue con el bug»
- L2: Evidence: `backend/app/auth/service.py` `delete_user_account` sets `created_by = NULL` on `FoodItem` rows owned by the user; `backend/app/foods/service.py:50` and `:134`/`:226` filter by `created_by IS NULL OR created_by = :user_id`, so those foods become globally visible. FKs `meal_items.food_item_id` and `user_favorites.food_item_id` have no `ON DELETE` action, so a referenced food cannot simply be deleted.
