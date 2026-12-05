import asyncio
import aiosqlite
from database import init_db, DB_PATH, add_photo

PLACES = [
    # --- ЛЕНСОВЕТА ---
    (
        "lensoveta", "1 корпус, 1 этаж (Зона у прохода)", "1 корпус, 1 этаж", "🪑 Зона у прохода",
        "Скамейки, автоматы с едой и кофе.",
        ["AgACAgIAAxkBAAIBB2sUHPTeviYMKuqMOPVL3iioxvAAJWkmsbmcCgSIttyJ8IUzkVAQADAgADeQADPQQ"]
    ),
    (
        "lensoveta", "2 корпус, 1 этаж (Baggins Coffee)", "2 корпус, 1 этаж", "☕ Baggins Coffee",
        "🕘 Пн–Сб 9:00–19:00 · Вс — выходной\n\nРозетки, микроволновка, много столиков, приятная музыка. Можно купить перекус и кофе.",
        [
            "AgACAgIAAxkBAAIBWwsUHC06nxqOH0PiqktFfFRVqkwoAAJxKmsbmcCgSBcM1VrWq1UwAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBXwsUHC2sUHDRJho8YCDqlpiTCYjEdElAAJyKmsbmcCgSDhI9MLC3rRUAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBYQsUHC0Z4f24uFhXUx3QK__UVAwJzKmsbmcCgSI6Ek8XJxb1XAQADAgADeQADPQQ"
        ]
    ),
    (
        "lensoveta", "2 корпус, 1 этаж (Зона отдыха)", "2 корпус, 1 этаж", "🐠 Зона отдыха у входа",
        "Аквариум с рыбками, два банкомата, пара мест.",
        [
            "AgACAgIAAxkBAAIBZQsUHC2U8OH6GFkbHoapQHRvup1odCoAAJlKmsbmcCgSE_p8by5txBLAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBZwsUHC2UE2sUHFhvU9fOTK8xXpBTrdF7NJCwLVeAAJ2KmsbmcCgSDsbv1L0AglrAQADAgADeQADPQQ"
        ]
    ),
    (
        "lensoveta", "2 корпус, 1 этаж (Профком)", "2 корпус, 1 этаж", "🤝 Профком",
        "Розетки, можно приятно провести время с другими студентами.",
        [
            "AgACAgIAAxkBAAIBaQsUHC2E8UH2WNna4175dT4tfwFAUqyWjzAAKQKmsbmcCgSJqaqxjkL882AQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBawsUHC2EDkIWFUSwHGKl5zu9qbGQTiHU_y7Y5Yu5AAJ4KmsbmcCgSC90NwABvAPFngEAAwIAA3kAAz0EY"
        ]
    ),
    (
        "lensoveta", "3 корпус, 1 этаж (Столовая)", "3 корпус, 1 этаж", "🍽 Столовая",
        "🕘 Пн–Пт 10:00–16:30 · Сб 10:00–15:00\n\nМного столиков, можно купить перекус.",
        [
            "AgACAgIAAxkBAAIBbQsUHC2Ed1j24m-kCm7Pk_Jm3M-CMfk_uAAJ5KmsbmcCgSBZbOfYXtpPGAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBbwsUHC2E8DkJeMHlGlu3mXFL4J3UwAAJ6KmsbmcCgSNMRNUnrO6B0AQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBcQsUHC2E3cADB7OGedqL-t0sRS-tAAJ-KmsbmcCgSMRNNuUrOG8oAQADAgADeQADPQQ"
        ]
    ),
    (
        "lensoveta", "3 корпус, 1 этаж (Читальный зал)", "3 корпус, 1 этаж", "📚 Читальный зал",
        "Много мест, настольные лампы, тихо.",
        ["AgACAgIAAxkBAAIBcwsUHC2EpY1ZR4dFT3I2oXTHcQ6XDAAKAKmsbmcCgSPOuYKirWivqAQADAgADeQADPQQ"]
    ),

    # --- БОЛЬШАЯ МОРСКАЯ ---
    (
        "morskaya", "1 корпус, 2 этаж (Библиотека)", "1 корпус, 2 этаж", "📖 Библиотека",
        "Тихо, удобные диваны.",
        [
            "AgACAgIAAxkBAAIBdQsUHC2EtzgK1YtnQh9ZfyB3xdZJAAKDKmsbmcCgSBZ-G7ktoEoVAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBdwsUHC2ExbIR6u3-qc8O-ZT5c8u9LUtz7c8C9k9_8mgCAAKmKmsbmcCgSAky6f1d6j3IAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBeQsUHC2E5sKcnA41mzB15oqZku4gAAJ7KmsbmcCgSKaP2oqJLx882AQADAgADeQADPQQ"
        ]
    ),
    (
        "morskaya", "1 корпус, 2 этаж (Читальный зал №1)", "1 корпус, 2 этаж", "📚 Читальный зал №1",
        "Много мест, есть розетки.",
        [
            "AgACAgIAAxkBAAIBewsUHC2E8UH2WNna4175dT4tfwFAUqyWjzAAKQKmsbmcCgSJqaqxjkL882AQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBfQsUHC2E3cADB7OGedqL-t0sRS-tAAJ-KmsbmcCgSMRNNuUrOG8oAQADAgADeQADPQQ"
        ]
    ),
    (
        "morskaya", "1 корпус, 2 этаж (Читальный зал №2)", "1 корпус, 2 этаж", "📚 Читальный зал №2",
        "Много мест, можно зарядить телефон.",
        [
            "AgACAgIAAxkBAAIBfwsUHC2EqY1ZR4dFT3I2oXTHcQ6XDAAKAKmsbmcCgSPOuYKirWivqAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBgQsUHC2E1d8T2H0drq3CDqlpiTCYjEdElAAJyKmsbmcCgSDhI9MLC3rRUAQADAgADeQADPQQ"
        ]
    ),
    (
        "morskaya", "1 корпус, 1 этаж (Baggins Coffee)", "1 корпус, 1 этаж", "☕ Baggins Coffee",
        "🕘 Пн–Пт 8:00–19:00 · Сб 9:00–18:00 · Вс — выходной\n\nМожно купить перекусить или кофе/чай, уютно.",
        [
            "AgACAgIAAxkBAAIBgwsUHC2E6m96gOh6bm7p6kL9kFhpAAJzKmsbmcCgSI6Ek8XJxb1XAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBhQsUHC2E2b4Q4h2jSrf9VQpSBjh7IvqTAAJ0KmsbmcCgSC90NwABvAPFngEAAwIAA3kAAz0EY",
            "AgACAgIAAxkBAAIBhwsUHC2E4EOMSHZQvE5n7B5cHjT9GkcAAKnKmsbmcCgSHHOiTnrESQ4AQADAgADeQADPQQ"
        ]
    ),
    (
        "morskaya", "1 корпус, 1 этаж (Зона у входа)", "1 корпус, 1 этаж", "🚪 Зона у входа",
        "Есть автомат с едой и банкоматы.",
        [
            "AgACAgIAAxkBAAIBiQsUHC2E0R3o9Gpyh0x5nQ66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBiwsUHC2E0z3m3Q_wXhK0fBfJkP2AACrCprG5nAoEgrYwAB3b2Z0c4BAAMCAAN5AAM9BBg",
            "AgACAgIAAxkBAAIBjQsUHC2E1hD3rqRU8kxJAAKqKmsbmcCgSJE-C_DalYJfAQADAgADeQADPQQ"
        ]
    ),
    (
        "morskaya", "2 корпус, 3 этаж (Зона у лестницы)", "2 корпус, 3 этаж", "🪑 Зона у лестницы",
        "Тихо, есть автомат с кофе, пару столиков, уютно.",
        [
            "AgACAgIAAxkBAAIBjwsUHC2E2HxX7eGjGiB5sWq66W2s2533AAKlKmsbmcCgSCV6-S_ZB5k9AQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBkQsUHC2E3Q_wXhK0fBfJkP2AACrCprG5nAoEgrYwAB3b2Z0c4BAAMCAAN5AAM9BBg",
            "AgACAgIAAxkBAAIBkwsUHC2E4EOMSHZQvE5n7B5cHjT9GkcAAKnKmsbmcCgSHHOiTnrESQ4AQADAgADeQADPQQ"
        ]
    ),
    (
        "morskaya", "2 корпус, 2 этаж (Зона у прохода)", "2 корпус, 2 этаж", "🚶 Зона у прохода",
        "Есть автомат с едой и кофе, тихо.",
        [
            "AgACAgIAAxkBAAIBlQsUHC2E0R3o9Gpyh0x5nQ66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBlwsUHC2E1hD3rqRU8kxJAAKqKmsbmcCgSJE-C_DalYJfAQADAgADeQADPQQ"
        ]
    ),
    (
        "morskaya", "5 корпус, 2 этаж (Коворкинг)", "5 корпус, 2 этаж", "💻 Коворкинг",
        "Много мест, есть розетки, уютно, есть автомат с едой и кофе.",
        [
            "AgACAgIAAxkBAAIBmQsUHC2E3cADB7OGedqL-t0sRS-tAAJ-KmsbmcCgSMRNNuUrOG8oAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBmwsUHC2E1d8T2H0drq3CDqlpiTCYjEdElAAJyKmsbmcCgSDhI9MLC3rRUAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBnQsUHC2E2b4Q4h2jSrf9VQpSBjh7IvqTAAJ0KmsbmcCgSC90NwABvAPFngEAAwIAA3kAAz0EY"
        ]
    ),
    (
        "morskaya", "5 корпус, 2 этаж (Столовая)", "5 корпус, 2 этаж", "🍽 Столовая",
        "🕘 Пн–Пт 10:00–18:00 · Сб 10:00–16:00\n\nМного мест, можно купить перекусить.",
        [
            "AgACAgIAAxkBAAIBnwsUHC2E4EOMSHZQvE5n7B5cHjT9GkcAAKnKmsbmcCgSHHOiTnrESQ4AQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBoQsUHC2E0R3o9Gpyh0x5nQ66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBowsUHC2E1hD3rqRU8kxJAAKqKmsbmcCgSJE-C_DalYJfAQADAgADeQADPQQ"
        ]
    ),

    # --- ГАСТЕЛЛО ---
    (
        "gastello", "1 корпус, 1 этаж (Место у прохода)", "1 корпус, 1 этаж", "🚶 Место у прохода",
        "Есть автоматы с едой и кофе.",
        [
            "AgACAgIAAxkBAAIBpQsUHC2E3cADB7OGedqL-t0sRS-tAAJ-KmsbmcCgSMRNNuUrOG8oAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBpwsUHC2E2HxX7eGjGiB5sWq66W2s2533AAKlKmsbmcCgSCV6-S_ZB5k9AQADAgADeQADPQQ"
        ]
    ),
    (
        "gastello", "1 этаж у главной лестницы (Столовая)", "1 этаж у главной лестницы", "🍽 Столовая",
        "Много мест, есть автоматы с едой и кофе, можно купить поесть.",
        [
            "AgACAgIAAxkBAAIBqQsUHC2E0R3o9Gpyh0x5nQ66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBqwsUHC2E1hD3rqRU8kxJAAKqKmsbmcCgSJE-C_DalYJfAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBrQsUHC2E3cADB7OGedqL-t0sRS-tAAJ-KmsbmcCgSMRNNuUrOG8oAQADAgADeQADPQQ"
        ]
    ),
    (
        "gastello", "1 корпус, 3 этаж (Профком)", "1 корпус, 3 этаж", "🎮 Профком",
        "Есть розетки, микроволновка, можно поиграть в приставку.",
        [
            "AgACAgIAAxkBAAIBrwsUHC2E2b4Q4h2jSrf9VQpSBjh7IvqTAAJ0KmsbmcCgSC90NwABvAPFngEAAwIAA3kAAz0EY",
            "AgACAgIAAxkBAAIBsQsUHC2E4EOMSHZQvE5n7B5cHjT9GkcAAKnKmsbmcCgSHHOiTnrESQ4AQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBswsUHC2E0R3o9Gpyh0x5nQ66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQ"
        ]
    ),
    (
        "gastello", "3 корпус, 2 этаж (Зона у прохода)", "3 корпус, 2 этаж", "🚶 Зона у прохода",
        "Много мест, есть автомат с кофе, есть розетки и банкомат. Рядом есть пианино, на котором можно поиграть.",
        [
            "AgACAgIAAxkBAAIBtQsUHC2E1hD3rqRU8kxJAAKqKmsbmcCgSJE-C_DalYJfAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBtwsUHC2E3cADB7OGedqL-t0sRS-tAAJ-KmsbmcCgSMRNNuUrOG8oAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBuQsUHC2E0R3o9Gpyh0x5nQ66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQ"
        ]
    ),
]

async def seed():
    await init_db()
    async with aiosqlite.connect(DB_PATH) as db:
        for bld in ["lensoveta", "morskaya", "gastello"]:
            async with db.execute("SELECT id FROM places WHERE building = ?", (bld,)) as cur:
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
            await add_photo(place_id, p)

    print("✅ База обновлена: Ленсовета, Большая Морская и Гастелло.")

if __name__ == "__main__":
    asyncio.run(seed())
