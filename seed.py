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
        ["AgACAgIAAxkBAAIBB2sUHBPteviYMKuqW0PVvl3iioxvAAJwKmsbmcCgSIttyJ8IUzkVAQADAgADeQADPQQ
"],
    ),
    (
        "lensoveta",
        "2 корпус, 1 этаж (Baggins Coffee)",
        "2 корпус, 1 этаж",
        "☕ Baggins Coffee",
        "🕘 Пн–Сб 9:00–19:00 · Вс — выходной\n\n"
        "Розетки, микроволновка, много столиков, приятная музыка. "
        "Можно купить перекус и кофе.",
        ["AgACAgIAAxkBAAIBCWsUHC0GnxqOH0PiqktFfFRVqkwoAAJxKmsbmcCgSBcM1VrWq1UwAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBC2sUHDRDrJho8YCDqlpiTCYjEdElAAJyKmsbmcCgSDhI9MLC3rRUAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBDWsUHDoTK24fueFhXKuX3QkC__UvAAJzKmsbmcCgSI6Ek8XJxb1XAQADAgADeQADPQQ
"],
    ),

    (
        "lensoveta",
        "2 корпус, 1 этаж (Зона отдыха)",
        "2 корпус, 1 этаж",
        "🐠 Зона отдыха у входа",
        "Аквариум с рыбками, два банкомата, пара мест.",
        ["AgACAgIAAxkBAAIBD2sUHEo8GFKbHbsaQPhRyuP1odCdAAJ1KmsbmcCgSE_p8by5txBLAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBEWsUHE-F9TK8xXpBTrdF7NJCwLVeAAJ2KmsbmcCgSDsbv1L0AglrAQADAgADeQADPQQ
"],
    ),
    (
        "lensoveta",
        "2 корпус, 1 этаж (Профком)",
        "2 корпус, 1 этаж",
        "🤝 Профком",
        "Розетки, можно приятно провести время с другими студентами.",
        ["AgACAgIAAxkBAAIBE2sUHF0NwA715dt4twfdAwqUZyP5AAJ3KmsbmcCgSAaqkqJLx882AQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBFWsUHGKl5zu9qbGQTiHU_y7Y5Yu5AAJ4KmsbmcCgSC90NwABvAPFngEAAwIAA3kAAz0E
"],
    ),
    (
        "lensoveta",
        "3 корпус, 1 этаж (Столовая)",
        "3 корпус, 1 этаж",
        "🍽 Столовая",
        "🕘 Пн–Пт 10:00–16:30 · Сб 10:00–15:00\n\n"
        "Много столиков, можно купить перекус.",
        ["AgACAgIAAxkBAAIBF2sUHHX6XznbgKJp7n3M-cMkfk_uAAJ5KmsbmcCgSBbzOfYXtpPGAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBGWsUHHp3c3Ad870Gedql-t0sRS-tAAJ-KmsbmcCgSMRNNuUrOG8oAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBG2sUHH-Py1ZR4dFT3I2oXTHcQ6XDAAKAKmsbmcCgSPOuYKirWivqAQADAgADeQADPQQ
"],
    ),
    (
        "lensoveta",
        "3 корпус, 1 этаж (Читальный зал)",
        "3 корпус, 1 этаж",
        "📚 Читальный зал",
        "Много мест, настольные лампы, тихо.",
        ["AgACAgIAAxkBAAIBHWsUHIra-0U6CxzlGOU-mSl40IYBAAKBKmsbmcCgSH34_Ywi6bvNAQADAgADeQADPQQ
"],
    ),

    # --- БОЛЬШАЯ МОРСКАЯ ---

    (
        "morskaya",
        "1 корпус, 2 этаж (Библиотека)",
        "1 корпус, 2 этаж",
        "📖 Библиотека",
        "Тихо, удобные диваны.",
        ["AgACAgIAAxkBAAIBH2sUHJ4Ls8bmXIvQIQvHmLU1Gx1GAAKCKmsbmcCgSJrThlBC-zEGAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBIWsUHKMy9gktYqmTh9D2fyB3xdZJAAKDKmsbmcCgSBZ-G7ktoEoVAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBI2sUHKc7egk91RNsaDfCFoXRzWG5AAKEKmsbmcCgSItaCITIK9qmAQADAgADeQADPQQ
"],
    ),
    (
        "morskaya",
        "1 корпус, 2 этаж (Читальный зал №1)",
        "1 корпус, 2 этаж",
        "📚 Читальный зал №1",
        "Много мест, есть розетки.",
        ["AgACAgIAAxkBAAIBJWsUHLB_eLsfEOPRGZ5kzsgn6zPlAAKGKmsbmcCgSGVG7q6fEwcnAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBJ2sUHLSbbccfr052f-FQsi7QFQRtAAKHKmsbmcCgSEyNJEZ-3hcZAQADAgADeQADPQQ
"],
    ),
    (
        "morskaya",
        "1 корпус, 2 этаж (Читальный зал №2)",
        "1 корпус, 2 этаж",
        "📚 Читальный зал №2",
        "Много мест, можно зарядить телефон.",
        ["AgACAgIAAxkBAAIBKWsUHLn0dH_res_ERE4ccDt5_t2HAAKIKmsbmcCgSHnXe5db0r7_AQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBK2sUHL6aMj5B1trTutwbdZQKgut2AAKJKmsbmcCgSC2Q5mnC80KAAQADAgADeQADPQQ
"],
    ),
    (
        "morskaya",
        "1 корпус, 1 этаж (Baggins Coffee)",
        "1 корпус, 1 этаж",
        "☕ Baggins Coffee",
        "🕘 Пн–Пт 8:00–19:00 · Сб 9:00–18:00 · Вс — выходной\n\n"
        "Можно купить перекусить или кофе/чай, уютно.",
        ["AgACAgIAAxkBAAIBLWsUHM5oF6ImaYu8Py0v6tltHR8mAAKLKmsbmcCgSBKaguG40vVOAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBL2sUHNkJEKafbXrgQWoKagfgEwtTAAKNKmsbmcCgSEskyUXeXxSDAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBMWsUHN2Vmt6IPh9yGMrDs9wME6uEAAKOKmsbmcCgSHKvBuswQS-XAQADAgADeQADPQQ
"],
    ),
    (
        "morskaya",
        "1 корпус, 1 этаж (Зона у входа)",
        "1 корпус, 1 этаж",
        "🚪 Зона у входа",
        "Есть автомат с едой и банкоматы.",
        ["AgACAgIAAxkBAAIBM2sUHOOdsdTTr3gJGlH7tOCdSAvbAAKQKmsbmcCgSI-Yiqkuox73AQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBNWsUHOil3tjxkUjXYTmezWK_gRc9AAKRKmsbmcCgSOgp-8hvss6sAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBN2sUHO2OIJXkwIbct-9KCl1_JdSbAAKSKmsbmcCgSP7c4ot2lrk6AQADAgADeQADPQQ
"],
    ),
    (
        "morskaya",
        "2 корпус, 3 этаж (Зона у лестницы)",
        "2 корпус, 3 этаж",
        "🪑 Зона у лестницы",
        "Тихо, есть автомат с кофе, пару столиков, уютно.",
        ["AgACAgIAAxkBAAIBOWsUHPqc4aUkN7IousJCRh6RSjtTAAKTKmsbmcCgSBlfip-2ffsjAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBO2sUHP-MW7We_UWkrpeR1L2gU4HYAAKUKmsbmcCgSLGGmFcS7ad6AQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBPWsUHQMXy1o8PzBGM_9H66lbovNIAAKVKmsbmcCgSFwW5ofhDp1iAQADAgADeQADPQQ
"],
    ),
    (
        "morskaya",
        "2 корпус, 2 этаж (Зона у прохода)",
        "2 корпус, 2 этаж",
        "🚶 Зона у прохода",
        "Есть автомат с едой и кофе, тихо.",
        ["AgACAgIAAxkBAAIBP2sUHQfLSt3qJTQFUBMScQVSJAhZAAKWKmsbmcCgSI5cE6AN0I6KAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBQWsUHQvI4IbmF9fWMgABSRpZPQcdLwAClyprG5nAoEglz5S3cVB0vwEAAwIAA3kAAz0E
"],
    ),
    (
        "morskaya",
        "5 корпус, 2 этаж (Коворкинг)",
        "5 корпус, 2 этаж",
        "💻 Коворкинг",
        "Много мест, есть розетки, уютно, есть автомат с едой и кофе.",
        ["AgACAgIAAxkBAAIBQ2sUHRohklmF3ToMd2HI57lCYi05AAKYKmsbmcCgSFe047ltCZEVAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBRWsUHR8uFchM8EdbjiwV2PqWuZ1hAAKZKmsbmcCgSHxbrJYtDWP-AQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBR2sUHSVzKFBkfTTkvNV9Im3FXhsFAAKaKmsbmcCgSHcQ7q01eyrdAQADAgADeQADPQQ
"],
    ),
    (
        "morskaya",
        "5 корпус, 2 этаж (Столовая)",
        "5 корпус, 2 этаж",
        "🍽 Столовая",
        "🕘 Пн–Пт 10:00–18:00 · Сб 10:00–16:00\n\n"
        "Много мест, можно купить перекусить.",
        ["AgACAgIAAxkBAAIBSWsUHSo--rSJMF1SoVaIKRGCy9ylAAKbKmsbmcCgSO3hLqXsWUXJAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBS2sUHTA_yuweVUEE_TtNqRtaENkEAAKcKmsbmcCgSN3rSvDI6lsfAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBTWsUHTUG4rZ0adx7CM9UuWZhkCcVAAKdKmsbmcCgSNC41A8mij15AQADAgADeQADPQQ
"],
    ),

    # --- ГАСТЕЛЛО ---
    (
        "gastello",
        "1 корпус, 1 этаж (Место у прохода)",
        "1 корпус, 1 этаж",
        "🚶 Место у прохода",
        "Есть автоматы с едой и кофе.",
        ["AgACAgIAAxkBAAIBT2sUHUz-n-CcV2UCGWwT3Jrc7gfqAAKeKmsbmcCgSBXOMXdWatrnAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBUWsUHVM1dUQWtZf-XEK74g2IN2rkAAKfKmsbmcCgSJF0lOa4S2nVAQADAgADeQADPQQ
"],
    ),
    (
        "gastello",
        "1 этаж у главной лестницы (Столовая)",
        "1 этаж у главной лестницы",
        "🍽 Столовая",
        "Много мест, есть автоматы с едой и кофе, можно купить поесть.",
        ["AgACAgIAAxkBAAIBU2sUHV2epxdQRArR6haqY0LHpigXAAKgKmsbmcCgSBhXNAKOxAPPAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBVWsUHWFbAjLSdv9oOLnaE-lx0O4vAAKhKmsbmcCgSMgKtU9I8K3oAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBV2sUHWaGDjzLAAENIE8VqSvHy3uRkQACoiprG5nAoEj3Ve-VQcmrVwEAAwIAA3kAAz0E
"],
    ),
    (
        "gastello",
        "1 корпус, 3 этаж (Профком)",
        "1 корпус, 3 этаж",
        "🎮 Профком",
        "Есть розетки, микроволновка, можно поиграть в приставку.",
        ["AgACAgIAAxkBAAIBWWsUHXVjdl13v5PAz8dNDlth3hKnAAKkKmsbmcCgSJwhbq7MOtRUAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBW2sUHXvs8jGGiB5qWQ6GWS2x2353AAKlKmsbmcCgSCV6-S_ZB5k9AQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBXWsUHYG1W7ulsUtz7c8C9k9_8mgCAAKmKmsbmcCgSAky6f1d6j3IAQADAgADeQADPQQ
"],
    ),
    (
        "gastello",
        "3 корпус, 2 этаж (Зона у прохода)",
        "3 корпус, 2 этаж",
        "🚶 Зона у прохода",
        "Много мест, есть автомат с кофе, есть розетки и банкомат. "
        "Рядом есть пианино, на котором можно поиграть.",
        ["AgACAgIAAxkBAAIBX2sUHY3Ln9MLXbvts2do5HjT9GkcAAKnKmsbmcCgSHHOiTnrESQ4AQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBYWsUHZRTLRNHlHWijCRs9NXCK40gAAKoKmsbmcCgSHTZOgEsHGLAAQADAgADeQADPQQ
", "AgACAgIAAxkBAAIBY2sUHZgwKnceY7mOGkMXWFyqKbGxAAKpKmsbmcCgSKijTYmNnylMAQADAgADeQADPQQ
"],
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
            await add_photo(place_id, p)

    print("✅ База обновлена: Ленсовета, Большая Морская и Гастелло.")


if __name__ == "__main__":
    asyncio.run(seed())
