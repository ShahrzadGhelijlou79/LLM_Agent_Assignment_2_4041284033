
import asyncio

from config import create_model_client
from agents.storyteller import create_storyteller_agent


async def main():
    client = create_model_client()
    storyteller = create_storyteller_agent(client)

    approved_story = """
    آراد هفت‌ساله با رباتی به نام بیپ به یک ماه کوچک رفت.
    آنجا دایناسوری به نام تی‌تی را دید.
    نقشه ستاره‌ای بیپ زیر یک سنگ بزرگ گیر کرده بود.
    آراد با پیدا کردن یک چوب محکم و کمک بیپ توانستند
    سنگ را کمی بالا ببرند و تی‌تی نقشه را بیرون آورد.
    آن‌ها با همکاری یکدیگر موفق شدند.
    در پایان، بیپ با نقشه راه خانه را پیدا کرد
    و آراد را به زمین بازگرداند.
    """

    result = await storyteller.run(
        task=f"""
        داستان تأییدشده زیر را برای بلندخوانی کودکانه
        جذاب‌تر و روان‌تر کن.

        خط داستانی، شخصیت‌ها، ترتیب اتفاقات،
        پیام اصلی و پایان را تغییر نده.

        APPROVED STORY:
        {approved_story}
        """
    )

    print("\n--- STORYTELLER OUTPUT ---\n")
    print(result.messages[-1].content)

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
