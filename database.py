import aiosqlite
import os

DB_PATH = "data/places.db"


async def init_db():
    os.makedirs("data", exist_ok=True)

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS places (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            building TEXT NOT NULL,
            location TEXT NOT NULL,
            short_location TEXT NOT NULL,
            name TEXT NOT NULL,
            description TEXT NOT NULL
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            place_id INTEGER NOT NULL,
            path TEXT NOT NULL
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            place_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS occupancy (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            place_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
        """)

        await db.commit()


# --- МЕСТА ---

async def get_places_by_building(building: str):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id, location, name FROM places WHERE building = ? ORDER BY id",
            (building,),
        ) as cur:
            return await cur.fetchall()


async def get_place(place_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id, name, description, building, location, short_location FROM places WHERE id = ?",
            (place_id,),
        ) as cur:
            return await cur.fetchone()


# --- ФОТО ---

async def add_photo(place_id: int, path: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO photos (place_id, path) VALUES (?, ?)",
            (place_id, path),
        )
        await db.commit()


async def get_photos(place_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT path FROM photos WHERE place_id = ? ORDER BY id",
            (place_id,),
        ) as cur:
            rows = await cur.fetchall()
            return [r[0] for r in rows]


# --- ОТЗЫВЫ ---

async def add_review(place_id: int, user_id: int, rating: int, ts: str):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT id FROM reviews WHERE place_id = ? AND user_id = ?",
            (place_id, user_id),
        ) as cur:
            existing = await cur.fetchone()

        if existing:
            await db.execute(
                "UPDATE reviews SET rating = ?, created_at = ? WHERE place_id = ? AND user_id = ?",
                (rating, ts, place_id, user_id),
            )
        else:
            await db.execute(
                "INSERT INTO reviews (place_id, user_id, rating, created_at) VALUES (?, ?, ?, ?)",
                (place_id, user_id, rating, ts),
            )
        await db.commit()


async def get_user_rating(place_id: int, user_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT rating FROM reviews WHERE place_id = ? AND user_id = ?",
            (place_id, user_id),
        ) as cur:
            row = await cur.fetchone()
            return row[0] if row else None


async def get_avg_rating(place_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT AVG(rating), COUNT(*) FROM reviews WHERE place_id = ?",
            (place_id,),
        ) as cur:
            return await cur.fetchone()


# --- ЗАНЯТОСТЬ ---

async def add_occupancy(place_id: int, user_id: int, score: int, ts: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO occupancy (place_id, user_id, score, created_at) VALUES (?, ?, ?, ?)",
            (place_id, user_id, score, ts),
        )
        await db.commit()


async def get_last_occupancy(place_id: int):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT score, created_at FROM occupancy WHERE place_id = ? ORDER BY id DESC LIMIT 1",
            (place_id,),
        ) as cur:
            return await cur.fetchone()