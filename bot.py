import asyncio
import os
from datetime import datetime
from aiogram.exceptions import TelegramBadRequest

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, FSInputFile, InputMediaPhoto

from config import BOT_TOKEN
from keyboards import buildings_kb, places_kb, place_actions_kb, score_kb
from database import (
    init_db, get_places_by_building, get_place,
    add_review, add_occupancy, get_avg_rating,
    get_last_occupancy, get_user_rating, get_photos,
)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

BUILDING_NAMES = {
    "morskaya": "Большая Морская",
    "gastello": "Гастелло",
    "lensoveta": "Ленсовета",
}


async def build_place_card(place_id: int, user_id: int, photo_index: int = 0):
    place = await get_place(place_id)
    if not place:
        return None

    _, name, description, building, location, short_location = place

    avg, count = await get_avg_rating(place_id)
    last_occ = await get_last_occupancy(place_id)
    my_rating = await get_user_rating(place_id, user_id)
    photos = await get_photos(place_id)

    rating_str = f"{avg:.1f} ⭐ (отзывов: {count})" if avg else "Пока нет оценок"
    occ_str = f"{last_occ[0]}/5 (в {last_occ[1]})" if last_occ else "пока нет данных"
    my_rating_str = f"\n👤 <b>Твоя оценка:</b> {my_rating} ⭐" if my_rating else ""

    caption = (
        f"<b>{name}</b>\n"
        f"📍 {BUILDING_NAMES.get(building, building)} · {short_location}\n\n"
        f"{description}\n\n"
        f"⭐ Рейтинг: {rating_str}\n"
        f"👥 Последняя оценка занятости: {occ_str}"
        f"{my_rating_str}"
    )

    photos_count = len(photos)
    if photo_index >= photos_count:
        photo_index = 0

    kb = place_actions_kb(place_id, building, photos_count=photos_count, photo_index=photo_index)

    return {
        "caption": caption,
        "keyboard": kb,
        "photos": photos,
        "photo_index": photo_index,
    }


# --- ХЭНДЛЕРЫ ---

@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        f"Привет, {message.from_user.first_name}! 👋\n\n"
        "Я бот <b>«Места отдыха ГУАП»</b>.\n"
        "Выбери корпус, чтобы посмотреть места для отдыха 🛋",
        reply_markup=buildings_kb(),
        parse_mode="HTML"
    )


@dp.callback_query(F.data.startswith("bld:"))
async def choose_building(cb: CallbackQuery):
    building = cb.data.split(":")[1]
    places = await get_places_by_building(building)

    if not places:
        try:
            await cb.message.edit_text(
                "В этом корпусе пока нет добавленных мест 😔",
                reply_markup=buildings_kb(),
                parse_mode="HTML"
            )
        except TelegramBadRequest:
            pass 
        await cb.answer()
        return

    text = f"<b>Корпус {BUILDING_NAMES.get(building, building)}</b>\n\nВыбери место отдыха:"
    try:
        await cb.message.edit_text(text, reply_markup=places_kb(places), parse_mode="HTML")
    except TelegramBadRequest:
        pass
    await cb.answer()


@dp.callback_query(F.data == "back_buildings")
async def back_to_buildings(cb: CallbackQuery):
    await cb.message.edit_text(
        "Выбери корпус, чтобы посмотреть места для отдыха 🛋",
        reply_markup=buildings_kb(),
        parse_mode="HTML"
    )
    await cb.answer()


@dp.callback_query(F.data == "noop")
async def noop(cb: CallbackQuery):
    await cb.answer()


@dp.callback_query(F.data.startswith("place:"))
async def show_place(cb: CallbackQuery):
    place_id = int(cb.data.split(":")[1])
    card = await build_place_card(place_id, cb.from_user.id)

    if not card:
        await cb.answer("Место не найдено", show_alert=True)
        return

    photos = card["photos"]
    caption = card["caption"]
    kb = card["keyboard"]

    if photos:
        await cb.message.delete()

        # <--- ИЗМЕНЕНО: Проверяем, file_id это или путь к файлу
        photo_to_send = photos[0]
        if not photo_to_send.startswith("AgAC"):  # Если это не file_id, а путь к файлу
            photo_to_send = FSInputFile(photo_to_send)

        await cb.message.answer_photo(
            photo=photo_to_send,
            caption=caption,
            reply_markup=kb,
            parse_mode="HTML"
        )
    else:
        await cb.message.edit_text(caption, reply_markup=kb, parse_mode="HTML")

    await cb.answer()


@dp.callback_query(F.data.startswith("ph:"))
async def switch_photo(cb: CallbackQuery):
    _, place_id_s, idx_s = cb.data.split(":")
    place_id, idx = int(place_id_s), int(idx_s)

    card = await build_place_card(place_id, cb.from_user.id, photo_index=idx)
    if not card or not card["photos"]:
        await cb.answer("Фото нет", show_alert=True)
        return

    photos = card["photos"]
    if idx >= len(photos):
        idx = 0

    # <--- ИЗМЕНЕНО: Проверяем, file_id это или путь к файлу
    photo_to_send = photos[idx]
    if not photo_to_send.startswith("AgAC"):
        photo_to_send = FSInputFile(photo_to_send)

    media = InputMediaPhoto(
        media=photo_to_send,
        caption=card["caption"],
        parse_mode="HTML"
    )
    await cb.message.edit_media(media=media, reply_markup=card["keyboard"])
    await cb.answer()


# --- ОЦЕНКА МЕСТА ---

@dp.callback_query(F.data.startswith("rate:"))
async def ask_rating(cb: CallbackQuery):
    place_id = int(cb.data.split(":")[1])
    await cb.message.edit_caption(
        caption="Поставь оценку месту (1 — плохо, 5 — отлично):",
        reply_markup=score_kb("setrate", place_id),
        parse_mode="HTML"
    )
    await cb.answer()


@dp.callback_query(F.data.startswith("setrate:"))
async def save_rating(cb: CallbackQuery):
    _, place_id_s, score_s = cb.data.split(":")
    place_id, score = int(place_id_s), int(score_s)
    ts = datetime.now().strftime("%d.%m.%Y %H:%M")

    await add_review(place_id, cb.from_user.id, score, ts)

    card = await build_place_card(place_id, cb.from_user.id)
    if not card:
        await cb.answer("Место не найдено", show_alert=True)
        return

    if card["photos"]:
        # <--- ИЗМЕНЕНО: Проверяем, file_id это или путь к файлу
        photo_to_send = card["photos"][0]
        if not photo_to_send.startswith("AgAC"):
            photo_to_send = FSInputFile(photo_to_send)

        media = InputMediaPhoto(
            media=photo_to_send,
            caption=card["caption"],
            parse_mode="HTML"
        )
        await cb.message.edit_media(media=media, reply_markup=card["keyboard"])
    else:
        await cb.message.edit_text(card["caption"], reply_markup=card["keyboard"], parse_mode="HTML")

    await cb.answer(f"Оценка {score} сохранена!")


# --- ОЦЕНКА ЗАНЯТОСТИ ---

@dp.callback_query(F.data.startswith("occ:"))
async def ask_occupancy(cb: CallbackQuery):
    place_id = int(cb.data.split(":")[1])
    await cb.message.edit_caption(
        caption="Насколько сейчас занято место?\n(1 — свободно, 5 — очень людно):",
        reply_markup=score_kb("setocc", place_id),
        parse_mode="HTML"
    )
    await cb.answer()


@dp.callback_query(F.data.startswith("setocc:"))
async def save_occupancy(cb: CallbackQuery):
    _, place_id_s, score_s = cb.data.split(":")
    place_id, score = int(place_id_s), int(score_s)
    ts = datetime.now().strftime("%d.%m.%Y %H:%M")

    await add_occupancy(place_id, cb.from_user.id, score, ts)

    card = await build_place_card(place_id, cb.from_user.id)
    if not card:
        await cb.answer("Место не найдено", show_alert=True)
        return

    if card["photos"]:
        # <--- ИЗМЕНЕНО: Проверяем, file_id это или путь к файлу
        photo_to_send = card["photos"][0]
        if not photo_to_send.startswith("AgAC"):
            photo_to_send = FSInputFile(photo_to_send)

        media = InputMediaPhoto(
            media=photo_to_send,
            caption=card["caption"],
            parse_mode="HTML"
        )
        await cb.message.edit_media(media=media, reply_markup=card["keyboard"])
    else:
        await cb.message.edit_text(card["caption"], reply_markup=card["keyboard"], parse_mode="HTML")

    await cb.answer("Занятость записана!")


# --- НАЗАД К СПИСКУ МЕСТ ---

@dp.callback_query(F.data.startswith("back_places:"))
async def back_to_places(cb: CallbackQuery):
    building = cb.data.split(":")[1]
    places = await get_places_by_building(building)

    if not places:
        await cb.message.edit_text(
            "В этом корпусе пока нет добавленных мест 😔",
            reply_markup=buildings_kb(),
            parse_mode="HTML"
        )
        await cb.answer()
        return

    text = f"<b>Корпус {BUILDING_NAMES.get(building, building)}</b>\n\nВыбери место отдыха:"

    if cb.message.photo:
        await cb.message.delete()
        await cb.message.answer(text, reply_markup=places_kb(places), parse_mode="HTML")
    else:
        await cb.message.edit_text(text, reply_markup=places_kb(places), parse_mode="HTML")

    await cb.answer()


# --- НОВЫЙ ХЭНДЛЕР ДЛЯ ПОЛУЧЕНИЯ ID ФОТО (ДЛЯ ТЕСТА) ---
# <--- ДОБАВЛЕНО: Этот хэндлер будет отвечать кодом, если ты отправишь боту картинку
@dp.message(F.photo)
async def get_photo_id(message: Message):
    file_id = message.photo[-1].file_id
    await message.answer(
        f"<b>ID этого фото:</b>\n\n<code>{file_id}</code>\n\n"
        "Скопируй его в блокнот.",
        parse_mode="HTML"
    )


# --- ЗАПУСК ---

async def main():
    await init_db()
    from seed import seed
    await seed()
    print("Бот запускается... Нажми Ctrl+C чтобы остановить.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
