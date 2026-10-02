import asyncio

from sqlalchemy import text

from src.database import get_db


async def add_user_data():
    """Вставка пользователя admin"""
    for session in get_db():
        try:
            session.execute(
                text("""
                    INSERT INTO users (username, hashed_password)
                    VALUES (
                        'admin',
                        '$argon2id$v=19$m=65536,t=3,p=4$ZKz13ntPKeU8B+D8fw8hJA$vaEKOSUcdHJ/Oc7owO9G3oOkMf57jyUYY/1zhiJ5+oo'
                    )
                    ON DUPLICATE KEY UPDATE username = username
                """)
            )
            session.commit()
            print("Пользователь admin успешно добавлен!")
        except Exception as e:
            session.rollback()
            print(f"Ошибка при вставке данных: {e}")
            raise
        finally:
            session.close()

async def main():
    await add_user_data()

if __name__ == '__main__':
    asyncio.run(main())