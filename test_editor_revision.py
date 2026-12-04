
import asyncio
import json
import re
from pathlib import Path

from config import create_model_client
from agents.author import create_author_agent
from agents.editor import create_editor_agent
from agents.storyteller import create_storyteller_agent


MAX_REVISION_ROUNDS = 2


def extract_status(text):
    match = re.search(
        r"STATUS:\s*(APPROVED|NEEDS_REVISION)",
        text,
        re.IGNORECASE
    )
    return match.group(1).upper() if match else "NEEDS_REVISION"


def extract_score(text):
    match = re.search(r"SCORE:\s*(\d+)", text, re.IGNORECASE)
    return int(match.group(1)) if match else 0


async def main():
    model_client = create_model_client()

    try:
        author = create_author_agent(model_client)
        editor = create_editor_agent(model_client)
        storyteller = create_storyteller_agent(model_client)

        input_path = Path("examples/inputs/input_revision_test.json")
        input_data = json.loads(input_path.read_text(encoding="utf-8"))

        request_text = json.dumps(
            input_data,
            ensure_ascii=False,
            indent=2
        )

        # An intentionally incomplete draft for testing the revision loop.
        current_story = """
        # ماجرای آراد

        آراد در یک جنگل زندگی می‌کرد.
        او تصمیم گرفت به تنهایی یک خانه بسازد.
        بدون کمک دوستانش خانه را ساخت و خوشحال شد.
        او فکر کرد همیشه باید همه کارها را خودش انجام دهد.
        """

        log_entries = []
        best_story = current_story
        best_score = -1

        print("Revision cycle test started.")

        for round_number in range(MAX_REVISION_ROUNDS + 1):
            print(f"\nEditor review {round_number + 1}...")

            editor_result = await editor.run(
                task=(
                    "درخواست اصلی کودک و داستان را بررسی کن. "
                    "طبق دستورالعمل خودت وضعیت، امتیاز و بازخورد بده.\n\n"
                    f"ORIGINAL INPUT:\n{request_text}\n\n"
                    f"STORY:\n{current_story}"
                )
            )

            editor_output = editor_result.messages[-1].content
            status = extract_status(editor_output)
            score = extract_score(editor_output)

            print("Editor status:", status)
            print("Editor score:", score)

            log_entries.append(
                f"EDITOR REVIEW {round_number + 1}:\n{editor_output}"
            )

            if score > best_score:
                best_score = score
                best_story = current_story

            if status == "APPROVED":
                best_story = current_story
                break

            if round_number == MAX_REVISION_ROUNDS:
                print("Maximum revision rounds reached.")
                break

            print(f"\nAuthor revision {round_number + 1}...")

            revision_result = await author.run(
                task=(
                    "داستان را بر اساس درخواست اصلی کودک و بازخورد "
                    "ویراستار اصلاح کن. تمام خواسته‌ها و محدودیت‌ها "
                    "را رعایت کن و بخش‌های درست را حفظ کن.\n\n"
                    f"ORIGINAL INPUT:\n{request_text}\n\n"
                    f"PREVIOUS STORY:\n{current_story}\n\n"
                    f"EDITOR FEEDBACK:\n{editor_output}"
                )
            )

            current_story = revision_result.messages[-1].content

            log_entries.append(
                f"AUTHOR REVISION {round_number + 1}:\n{current_story}"
            )

        print("\nStoryteller is preparing the final version...")

        storyteller_result = await storyteller.run(
            task=(
                "داستان زیر را برای بلندخوانی کودکانه روان‌تر و جذاب‌تر کن. "
                "شخصیت‌ها، رویدادهای اصلی، پیام و پایان را حفظ کن.\n\n"
                f"STORY:\n{best_story}"
            )
        )

        final_story = storyteller_result.messages[-1].content
        log_entries.append("FINAL STORYTELLER OUTPUT:\n" + final_story)

        log_path = Path("logs/revision_cycle_test.txt")
        log_path.parent.mkdir(exist_ok=True)

        log_path.write_text(
            "\n\n" + "=" * 60 + "\n\n".join(log_entries),
            encoding="utf-8"
        )

        print("\nRevision cycle test completed.")
        print("Selected editor score:", best_score)
        print("Log saved to:", log_path)

    finally:
        await model_client.close()


if __name__ == "__main__":
    asyncio.run(main())
