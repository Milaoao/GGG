from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def buildings_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏛 Большая Морская", callback_data="bld:morskaya")],
        [InlineKeyboardButton(text="🏛 Гастелло", callback_data="bld:gastello")],
        [InlineKeyboardButton(text="🏛 Ленсовета", callback_data="bld:lensoveta")],
    ])


def places_kb(places):
    kb = []
    # Теперь places возвращает (id, location, name)
    for place_id, location, name in places:
        kb.append([InlineKeyboardButton(text=location, callback_data=f"place:{place_id}")])
    kb.append([InlineKeyboardButton(text="⬅️ Назад к корпусам", callback_data="back_buildings")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


def place_actions_kb(place_id: int, building: str, photos_count: int = 0, photo_index: int = 0):
    kb = []

    # Ряд листания фото — только если фото больше одного
    if photos_count > 1:
        row = [
            InlineKeyboardButton(
                text="◀️",
                callback_data=f"ph:{place_id}:{(photo_index - 1) % photos_count}",
            ),
            InlineKeyboardButton(
                text=f"Фото {photo_index + 1}/{photos_count}",
                callback_data="noop",
            ),
            InlineKeyboardButton(
                text="▶️",
                callback_data=f"ph:{place_id}:{(photo_index + 1) % photos_count}",
            ),
        ]
        kb.append(row)

    kb.append([InlineKeyboardButton(text="⭐ Оценить место (1-5)", callback_data=f"rate:{place_id}")])
    kb.append([InlineKeyboardButton(text="👥 Оценить занятость (1-5)", callback_data=f"occ:{place_id}")])
    kb.append([InlineKeyboardButton(text="⬅️ Назад к списку", callback_data=f"back_places:{building}")])
    return InlineKeyboardMarkup(inline_keyboard=kb)


def score_kb(prefix: str, place_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=str(i), callback_data=f"{prefix}:{place_id}:{i}")
         for i in range(1, 6)]
    ])