import asyncio
import aiosqlite
from database import init_db, DB_PATH, add_photo

PLACES = [
    # --- ЛЕНСОВЕТА ---
    (
        "lensoveta", "1 корпус, 1 этаж (Зона у прохода)", "1 корпус, 1 этаж", "🪑 Зона у прохода",
        "Скамейки, автоматы с едой и кофе.",
        ["AgACAgIAAxkBAAIBQ2sUHRohklmF3ToMd2HI57lCYi05AAKYKmsbmcCgSFe047ltCZEVAQADAgADeQADPQQZ"]
    ),
    (
        "lensoveta", "2 корпус, 1 этаж (Baggins Coffee)", "2 корпус, 1 этаж", "☕ Baggins Coffee",
        "🕘 Пн–Сб 9:00–19:00 · Вс — выходной\n\nРозетки, микроволновка, много столиков, приятная музыка. Можно купить перекус и кофе.",
        [
            "AgACAgIAAxkBAAIBP2sUHQfLSt3qJTQFUBMScQVSJAhZAAKWKmsbmcCgSI5cE6AN0I6KAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBPWsUHQMXy1o8PzBGM_9H66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBO2sUHP-MW7We_UWkrpeR1L2gU4HYAAKUKmsbmcCgSLGGmFcS7ad6AQADAgADeQADPQQY"
        ]
    ),
    (
        "lensoveta", "2 корпус, 1 этаж (Зона отдыха)", "2 корпус, 1 этаж", "🐠 Зона отдыха у входа",
        "Аквариум с рыбками, два банкомата, пара мест.",
        [
            "AgACAgIAAxkBAAIBOWsUHPqc4aUkN7IousJCRh6RSjtTAAKTKmsbmcCgSBlfip-2ffsjAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBNWsUHOil3tjxkUjXYTmezWK_gRc9AAKRKmsbmcCgSOgp-8hvss6sAQADAgADeQADPQQY"
        ]
    ),
    (
        "lensoveta", "2 корпус, 1 этаж (Профком)", "2 корпус, 1 этаж", "🤝 Профком",
        "Розетки, можно приятно провести время с другими студентами.",
        [
            "AgACAgIAAxkBAAIBM2sUHOOdsdTTr3gJGlH7tOCdSAvbAAKQKmsbmcCgSI-Yiqkuox73AQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBMWsUHN2Vmt6IPh9yGMrDs9wME6uEAAKOKmsbmcCgSHKvBuswQS-XAQADAgADeQADPQQY"
        ]
    ),
    (
        "lensoveta", "3 корпус, 1 этаж (Столовая)", "3 корпус, 1 этаж", "🍽 Столовая",
        "🕘 Пн–Пт 10:00–16:30 · Сб 10:00–15:00\n\nМного столиков, можно купить перекус.",
        [
            "AgACAgIAAxkBAAIBLWsUHM5oF6ImaYu8Py0v6tltHR8mAAKLKmsbmcCgSBKaguG40vVOAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBK2sUHL6aMj5B1trTutwbdZQKgut2AAKJKmsbmcCgSC2Q5mnC80KAAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBKWsUHLn0dH_res_ERE4ccDt5_t2HAAKIKmsbmcCgSHnXe5db0r7_AQADAgADeQADPQQY"
        ]
    ),
    (
        "lensoveta", "3 корпус, 1 этаж (Читальный зал)", "3 корпус, 1 этаж", "📚 Читальный зал",
        "Много мест, настольные лампы, тихо.",
        ["AgACAgIAAxkBAAIBJWsUHLB_eLsfEOPRGZ5kzsgn6zPlAAKGKmsbmcCgSGVG7q6fEwcnAQADAgADeQADPQQY"]
    ),

    # --- БОЛЬШАЯ МОРСКАЯ ---
    (
        "morskaya", "1 корпус, 2 этаж (Библиотека)", "1 корпус, 2 этаж", "📖 Библиотека",
        "Тихо, удобные диваны.",
        [
            "AgACAgIAAxkBAAIBI2sUHKc7egk91RNsaDfCFoXRzWG5AAKEKmsbmcCgSItaCITIK9qmAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBIWsUHKMy9gktYqmTh9D2fyB3xdZJAAKDKmsbmcCgSBZ-G7ktoEoVAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBHWsUHIra-0U6CxzlGOU-mSl40IYBAAKBKmsbmcCgSH34_Ywi6bvNAQADAgADeQADPQQY"
        ]
    ),
    (
        "morskaya", "1 корпус, 2 этаж (Читальный зал №1)", "1 корпус, 2 этаж", "📚 Читальный зал №1",
        "Много мест, есть розетки.",
        [
            "AgACAgIAAxkBAAIBG2sUHH-Py1ZR4dFT3I2oXTHcQ6XDAAKAKmsbmcCgSPOuYKirWivqAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBF2sUHHX6XznbgKJp7n3M-cMkfk_uAAJ5KmsbmcCgSBbzOfYXtpPGAQADAgADeQADPQQZ"
        ]
    ),
    (
        "morskaya", "1 корпус, 2 этаж (Читальный зал №2)", "1 корпус, 2 этаж", "📚 Читальный зал №2",
        "Много мест, можно зарядить телефон.",
        [
            "AgACAgIAAxkBAAIBFWsUHGKl5zu9qbGQTiHU_y7Y5Yu5AAJ4KmsbmcCgSC90NwABvAPFngEAAwIAA3kAAz0EY",
            "AgACAgIAAxkBAAIBEWsUHE-F9TK8xXpBTrdF7NJCwLVeAAJ2KmsbmcCgSDsbv1L0AglrAQADAgADeQADPQQY"
        ]
    ),
    (
        "morskaya", "1 корпус, 1 этаж (Baggins Coffee)", "1 корпус, 1 этаж", "☕ Baggins Coffee",
        "🕘 Пн–Пт 8:00–19:00 · Сб 9:00–18:00 · Вс — выходной\n\nМожно купить перекусить или кофе/чай, уютно.",
        [
            "AgACAgIAAxkBAAIBD2sUHEo8GFKbHbsaQPhRyuP1odCdAAJ1KmsbmcCgSE_p8by5txBLAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBC2sUHDRDrJho8YCDqlpiTCYjEdElAAJyKmsbmcCgSDhI9MLC3rRUAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBCWsUHC0GnxqOH0PiqktFfFRVqkwoAAJxKmsbmcCgSBcM1VrWq1UwAQADAgADeQADPQQX"
        ]
    ),
    (
        "morskaya", "1 корпус, 1 этаж (Зона у входа)", "1 корпус, 1 этаж", "🚪 Зона у входа",
        "Есть автомат с едой и банкоматы.",
        [
            "AgACAgIAAxkBAAIBB2sUHBPteviYMKuqW0PVvl3iioxvAAJwKmsbmcCgSIttyJ8IUzkVAQADAgADeQADPQQ",
            "AgACAgIAAxkBAAIBQWsUHQvI4IbmF9fWMgABSRpZPQcdLwAClyprG5nAoEglz5S3cVB0vwEAAwIAA3kAAz0EY",
            "AgACAgIAAxkBAAIBR2sUHSVzKFBkfTTkvNV9Im3FXhsFAAKaKmsbmcCgSHcQ7q01eyrdAQADAgADeQADPQQY"
        ]
    ),
    (
        "morskaya", "2 корпус, 3 этаж (Зона у лестницы)", "2 корпус, 3 этаж", "🪑 Зона у лестницы",
        "Тихо, есть автомат с кофе, пару столиков, уютно.",
        [
            "AgACAgIAAxkBAAIBS2sUHTA_yuweVUEE_TtNqRtaENkEAAKcKmsbmcCgSN3rSvDI6lsfAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBSWsUHSo--rSJMF1SoVaIKRGCy9ylAAKbKmsbmcCgSO3hLqXsWUXJAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBTWsUHTUG4rZ0adx7CM9UuWZhkCcVAAKdKmsbmcCgSNC41A8mij15AQADAgADeQADPQQY"
        ]
    ),
    (
        "morskaya", "2 корпус, 2 этаж (Зона у прохода)", "2 корпус, 2 этаж", "🚶 Зона у прохода",
        "Есть автомат с едой и кофе, тихо.",
        [
            "AgACAgIAAxkBAAIBT2sUHUz-n-CcV2UCGWwT3Jrc7gfqAAKeKmsbmcCgSBXOMXdWatrnAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBUWsUHVM1dUQWtZf-XEK74g2IN2rkAAKfKmsbmcCgSJF0lOa4S2nVAQADAgADeQADPQQY"
        ]
    ),
    (
        "morskaya", "5 корпус, 2 этаж (Коворкинг)", "5 корпус, 2 этаж", "💻 Коворкинг",
        "Много мест, есть розетки, уютно, есть автомат с едой и кофе.",
        [
            "AgACAgIAAxkBAAIBU2sUHV2epxdQRArR6haqY0LHpigXAAKgKmsbmcCgSBhXNAKOxAPPAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBVWsUHWFbAjLSdv9oOLnaE-lx0O4vAAKhKmsbmcCgSMgKtU9I8K3oAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBV2sUHWaGDjzLAAENIE8VqSvHy3uRkQACoiprG5nAoEj3Ve-VQcmrVwEAAwIAA3kAAz0EY"
        ]
    ),
    (
        "morskaya", "5 корпус, 2 этаж (Столовая)", "5 корпус, 2 этаж", "🍽 Столовая",
        "🕘 Пн–Пт 10:00–18:00 · Сб 10:00–16:00\n\nМного мест, можно купить перекусить.",
        [
            "AgACAgIAAxkBAAIBWWsUHXVjdl13v5PAz8dNDlth3hKnAAKkKmsbmcCgSJwhbq7MOtRUAQADAgADeQADPQQZ",
            "AgACAgIAAxkBAAIBW2sUHXvs8jGGiB5qWQ6GWS2x2353AAKlKmsbmcCgSCV6-S_ZB5k9AQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBXWsUHYG1W7ulsUtz7c8C9k9_8mgCAAKmKmsbmcCgSAky6f1d6j3IAQADAgADeQADPQQ"
        ]
    ),

    # --- ГАСТЕЛЛО ---
    (
        "gastello", "1 корпус, 1 этаж (Место у прохода)", "1 корпус, 1 этаж", "🚶 Место у прохода",
        "Есть автоматы с едой и кофе.",
        [
            "AgACAgIAAxkBAAIBX2sUHY3Ln9MLXbvts2do5HjT9GkcAAKnKmsbmcCgSHHOiTnrESQ4AQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBYWsUHZRTLRNHlHWijCRs9NXCK40gAAKoKmsbmcCgSHTZOgEsHGLAAQADAgADeQADPQQY"
        ]
    ),
    (
        "gastello", "1 этаж у главной лестницы (Столовая)", "1 этаж у главной лестницы", "🍽 Столовая",
        "Много мест, есть автоматы с едой и кофе, можно купить поесть.",
        [
            "AgACAgIAAxkBAAIBY2sUHZgwKnceY7mOGkMXWFyqKbGxAAKpKmsbmcCgSKijTYmNnylMAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBZWsUHaMU8c8-Q1jE1hD3rqRU8kxJAAKqKmsbmcCgSJE-C_DalYJfAQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBZ2sUHapBQ2wD8jX1eK9Z5uYbwYqKAAKrKmsbmcCgSCZ8t8l80e0sAQADAgADeQADPQQY"
        ]
    ),
    (
        "gastello", "1 корпус, 3 этаж (Профком)", "1 корпус, 3 этаж", "🎮 Профком",
        "Есть розетки, микроволновка, можно поиграть в приставку.",
        [
            "AgACAgIAAxkBAAIBaW''sUHa0z3m3Q_wXhK0fBfJkP2AACrCprG5nAoEgrYwAB3b2Z0c4BAAMCAAN5AAM9BBg",
            "AgACAgIAAxkBAAIBa2sUHbIh9wX1eK9Z5uYbwYqKAAKtKmsbmcCgSDsYj8k7BfJkP2AQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBbWsUHbch9wX1eK9Z5uYbwYqKAAKuKmsbmcCgSDsYj8k7BfJkP2AQADAgADeQADPQQY"
        ]
    ),
    (
        "gastello", "3 корпус, 2 этаж (Зона у прохода)", "3 корпус, 2 этаж", "🚶 Зона у прохода",
        "Много мест, есть автомат с кофе, есть розетки и банкомат. Рядом есть пианино, на котором можно поиграть.",
        [
            "AgACAgIAAxkBAAIBb2sUHb0h9wX1eK9Z5uYbwYqKAAKvKmsbmcCgSDsYj8k7BfJkP2AQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBcWsUHcIh9wX1eK9Z5uYbwYqKAAKwKmsbmcCgSDsYj8k7BfJkP2AQADAgADeQADPQQY",
            "AgACAgIAAxkBAAIBc2sUHcch9wX1eK9Z5uYbwYqKAAKxKmsbmcCgSDsYj8k7BfJkP2AQADAgADeQADPQQY"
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
