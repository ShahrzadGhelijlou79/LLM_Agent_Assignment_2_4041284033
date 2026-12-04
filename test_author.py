
import asyncio

from config import create_model_client
from agents.author import create_author_agent


async def main():
    client = create_model_client()
    author = create_author_agent(client)

    result = await author.run(
        task=(
            "برای یک کودک ۷ ساله به نام آراد که به فضا و دایناسورها "
            "علاقه دارد، داستانی کوتاه درباره دوستی و همکاری بنویس. "
            "داستان باید یک ربات مهربان و یک دایناسور کوچک داشته باشد."
        )
    )

    print("\n--- AUTHOR OUTPUT ---\n")
    print(result.messages[-1].content)

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
