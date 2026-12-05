import asyncio
import aiosqlite

from database import init_db, DB_PATH, add_photo

# (building, location, short_location, name, description, [фото])
PLACES = [
    # --- ЛЕНСОВЕТА ---
    (
        "lensoveta",
        "1 корпус, 1 этаж (Зона у прохода)",
        "1 корпус, 1 этаж",
        "🪑 Зона у прохода",
        "Скамейки, автоматы с едой и кофе.",
        ["photos/lensoveta_1a.jpg"],
    ),
    (
        "lensoveta",
        "2 корпус, 1 этаж (Baggins Coffee)",
        "2 корпус, 1 этаж",
        "☕ Baggins Coffee",
        "🕘 Пн–Сб 9:00–19:00 · Вс — выходной\n\n"
        "Розетки, микроволновка, много столиков, приятная музыка. "
        "Можно купить перекус и кофе.",
        ["photos/lensoveta_2a.jpg", "photos/lensoveta_2b.jpg", "photos/lensoveta_2c.jpg"],
    ),

    (
        "lensoveta",
        "2 корпус, 1 этаж (Зона отдыха)",
        "2 корпус, 1 этаж",
        "🐠 Зона отдыха у входа",
        "Аквариум с рыбками, два банкомата, пара мест.",
        ["photos/lensoveta_5a.jpg", "photos/lensoveta_5b.jpg"],
    ),
    (
        "lensoveta",
        "2 корпус, 1 этаж (Профком)",
        "2 корпус, 1 этаж",
        "🤝 Профком",
        "Розетки, можно приятно провести время с другими студентами.",
        ["photos/lensoveta_6a.jpg", "photos/lensoveta_6b.jpg"],
    ),
    (
        "lensoveta",
        "3 корпус, 1 этаж (Столовая)",
        "3 корпус, 1 этаж",
        "🍽 Столовая",
        "🕘 Пн–Пт 10:00–16:30 · Сб 10:00–15:00\n\n"
        "Много столиков, можно купить перекус.",
        ["photos/lensoveta_3a.jpg", "photos/lensoveta_3b.jpg", "photos/lensoveta_3c.jpg"],
    ),
    (
        "lensoveta",
        "3 корпус, 1 этаж (Читальный зал)",
        "3 корпус, 1 этаж",
        "📚 Читальный зал",
        "Много мест, настольные лампы, тихо.",
        ["photos/lensoveta_4a.jpg"],
    ),

    # --- БОЛЬШАЯ МОРСКАЯ ---

    (
        "morskaya",
        "1 корпус, 2 этаж (Библиотека)",
        "1 корпус, 2 этаж",
        "📖 Библиотека",
        "Тихо, удобные диваны.",
        ["photos/bm_3a.jpg", "photos/bm_3b.jpg", "photos/bm_3c.jpg"],
    ),
    (
        "morskaya",
        "1 корпус, 2 этаж (Читальный зал №1)",
        "1 корпус, 2 этаж",
        "📚 Читальный зал №1",
        "Много мест, есть розетки.",
        ["photos/bm_4a.jpg", "photos/bm_4b.jpg"],
    ),
    (
        "morskaya",
        "1 корпус, 2 этаж (Читальный зал №2)",
        "1 корпус, 2 этаж",
        "📚 Читальный зал №2",
        "Много мест, можно зарядить телефон.",
        ["photos/bm_5a.jpg", "photos/bm_5b.jpg"],
    ),
    (
        "morskaya",
        "1 корпус, 1 этаж (Baggins Coffee)",
        "1 корпус, 1 этаж",
        "☕ Baggins Coffee",
        "🕘 Пн–Пт 8:00–19:00 · Сб 9:00–18:00 · Вс — выходной\n\n"
        "Можно купить перекусить или кофе/чай, уютно.",
        ["photos/bm_6a.jpg", "photos/bm_6b.jpg", "photos/bm_6c.jpg"],
    ),
    (
        "morskaya",
        "1 корпус, 1 этаж (Зона у входа)",
        "1 корпус, 1 этаж",
        "🚪 Зона у входа",
        "Есть автомат с едой и банкоматы.",
        ["photos/bm_7a.jpg", "photos/bm_7b.jpg", "photos/bm_7c.jpg"],
    ),
    (
        "morskaya",
        "2 корпус, 3 этаж (Зона у лестницы)",
        "2 корпус, 3 этаж",
        "🪑 Зона у лестницы",
        "Тихо, есть автомат с кофе, пару столиков, уютно.",
        ["photos/bm_1a.jpg", "photos/bm_1b.jpg", "photos/bm_1c.jpg"],
    ),
    (
        "morskaya",
        "2 корпус, 2 этаж (Зона у прохода)",
        "2 корпус, 2 этаж",
        "🚶 Зона у прохода",
        "Есть автомат с едой и кофе, тихо.",
        ["photos/bm_2a.jpg", "photos/bm_2b.jpg"],
    ),
    (
        "morskaya",
        "5 корпус, 2 этаж (Коворкинг)",
        "5 корпус, 2 этаж",
        "💻 Коворкинг",
        "Много мест, есть розетки, уютно, есть автомат с едой и кофе.",
        ["photos/bm_8a.jpg", "photos/bm_8b.jpg", "photos/bm_8c.jpg"],
    ),
    (
        "morskaya",
        "5 корпус, 2 этаж (Столовая)",
        "5 корпус, 2 этаж",
        "🍽 Столовая",
        "🕘 Пн–Пт 10:00–18:00 · Сб 10:00–16:00\n\n"
        "Много мест, можно купить перекусить.",
        ["photos/bm_9a.jpg", "photos/bm_9b.jpg", "photos/bm_9c.jpg"],
    ),

    # --- ГАСТЕЛЛО ---
    (
        "gastello",
        "1 корпус, 1 этаж (Место у прохода)",
        "1 корпус, 1 этаж",
        "🚶 Место у прохода",
        "Есть автоматы с едой и кофе.",
        ["photos/gst_1a.jpg", "photos/gst_1b.jpg"],
    ),
    (
        "gastello",
        "1 этаж у главной лестницы (Столовая)",
        "1 этаж у главной лестницы",
        "🍽 Столовая",
        "Много мест, есть автоматы с едой и кофе, можно купить поесть.",
        ["photos/gst_2a.jpg", "photos/gst_2b.jpg", "photos/gst_2c.jpg"],
    ),
    (
        "gastello",
        "1 корпус, 3 этаж (Профком)",
        "1 корпус, 3 этаж",
        "🎮 Профком",
        "Есть розетки, микроволновка, можно поиграть в приставку.",
        ["photos/gst_4a.jpg", "photos/gst_4b.jpg", "photos/gst_4c.jpg"],
    ),
    (
        "gastello",
        "3 корпус, 2 этаж (Зона у прохода)",
        "3 корпус, 2 этаж",
        "🚶 Зона у прохода",
        "Много мест, есть автомат с кофе, есть розетки и банкомат. "
        "Рядом есть пианино, на котором можно поиграть.",
        ["photos/gst_3a.jpg", "photos/gst_3b.jpg", "photos/gst_3c.jpg"],
    ),
]


async def seed():
    await init_db()
    async with aiosqlite.connect(DB_PATH) as db:
        # Очищаем старые данные для всех трех корпусов
        for bld in ["lensoveta", "morskaya", "gastello"]:
            async with db.execute(
                    "SELECT id FROM places WHERE building = ?", (bld,)
            ) as cur:
                old_ids = [r[0] for r in await cur.fetchall()]

            for pid in old_ids:
                await db.execute("DELETE FROM photos WHERE place_id = ?", (pid,))
                await db.execute("DELETE FROM reviews WHERE place_id = ?", (pid,))
                await db.execute("DELETE FROM occupancy WHERE place_id = ?", (pid,))
            await db.execute("DELETE FROM places WHERE building = ?", (bld,))

        await db.commit()

    for building, location, short_location, name, desc, photos in PLACES:
        async with aiosqlite.connect(DB_PATH) as db:
            cur = await db.execute(
                "INSERT INTO places (building, location, short_location, name, description) VALUES (?, ?, ?, ?, ?)",
                (building, location, short_location, name, desc),
            )
            place_id = cur.lastrowid
            await db.commit()

        for p in photos:
            #await add_photo(place_id, p)

    print("✅ База обновлена: Ленсовета, Большая Морская и Гастелло.")


if __name__ == "__main__":
    asyncio.run(seed())
