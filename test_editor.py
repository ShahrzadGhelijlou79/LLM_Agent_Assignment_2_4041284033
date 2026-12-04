
import asyncio

from config import create_model_client
from agents.editor import create_editor_agent


async def main():
    client = create_model_client()
    editor = create_editor_agent(client)

    story = """
    آراد هفت‌ساله عاشق فضا و دایناسورها بود.
    او با رباتی به نام بیپ به یک ماه کوچک رفت.
    آنجا دایناسوری به نام تی‌تی را دید که نقشه ستاره‌ای را
    زیر یک سنگ پیدا کرده بود.
    آراد و بیپ با همکاری یکدیگر سنگ را جابه‌جا کردند
    و تی‌تی نقشه را بیرون آورد.
    آن‌ها فهمیدند که همکاری باعث موفقیت می‌شود.
    """

    result = await editor.run(
        task=f"""
        لطفاً داستان زیر را بر اساس معیارهای تعیین‌شده
        در دستورالعمل خودت ارزیابی کن.

        STORY:
        {story}
        """
    )

    print("\n--- EDITOR OUTPUT ---\n")
    print(result.messages[-1].content)

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
