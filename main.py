
import argparse
import asyncio
import json
import re
from datetime import datetime
from pathlib import Path

from config import create_model_client
from agents.author import create_author_agent
from agents.editor import create_editor_agent
from agents.storyteller import create_storyteller_agent


MAX_REVISION_ROUNDS = 2


def extract_title(text):
    """Extract the first Markdown heading as the story title."""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return "داستان اختصاصی کودک"


def extract_score(editor_output):
    """Extract the editor score from its response."""
    match = re.search(r"SCORE:\s*(\d+)", editor_output, re.IGNORECASE)
    return int(match.group(1)) if match else 0



def count_story_words(text):
    """Count story words, excluding Markdown headings."""
    lines = [
        line for line in text.splitlines()
        if not line.strip().startswith("#")
    ]
    story_text = "\n".join(lines)
    return len(story_text.split())


def extract_status(editor_output):
    """Extract the editor approval status."""
    match = re.search(
        r"STATUS:\s*(APPROVED|NEEDS_REVISION)",
        editor_output,
        re.IGNORECASE,
    )
    return match.group(1).upper() if match else "NEEDS_REVISION"


def get_age_range(age):
    """Create an age range around the child's age."""
    lower = max(3, age - 1)
    upper = age + 1
    return f"{lower}-{upper}"


def save_log(log_entries):
    """Save the agent interaction history."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = log_dir / f"run_{timestamp}.txt"

    with log_path.open("w", encoding="utf-8") as file:
        for entry in log_entries:
            file.write(entry)
            file.write("\n\n" + "=" * 70 + "\n\n")

    print(f"Interaction log saved to: {log_path}")


async def generate_story(input_data):
    model_client = create_model_client()
    log_entries = []

    try:
        # Create the three independent agents.
        author = create_author_agent(model_client)
        editor = create_editor_agent(model_client)
        storyteller = create_storyteller_agent(model_client)

        print("Three agents initialized successfully.")

        # Prepare the child's request.
        request_text = json.dumps(
            input_data,
            ensure_ascii=False,
            indent=2,
        )

        # Step 1: Author creates the initial draft.
        print("\n[1/4] Author is writing the initial story...")

        author_result = await author.run(
            task=(
                "بر اساس اطلاعات زیر یک داستان اختصاصی کودک بنویس. "
                "تمام خواسته‌ها و محدودیت‌ها را رعایت کن.\n\n"
                f"INPUT:\n{request_text}"
            )
        )

        current_story = author_result.messages[-1].content
        current_title = extract_title(current_story)

        log_entries.append(
            "INITIAL AUTHOR DRAFT:\n" + current_story
        )

        # Keep the best version based on the editor's score.
        best_story = current_story
        best_title = current_title
        best_score = -1
        approved = False

        # Step 2: Editor reviews the draft.
        for round_number in range(MAX_REVISION_ROUNDS + 1):
            print(
                f"\n[2/4] Editor is reviewing "
                f"the story (review {round_number + 1})..."
            )

            editor_result = await editor.run(
                task=("درخواست اصلی کودک و داستان زیر را با معیارهای دستورالعمل خودت "
                "بررسی کن و پاسخ را با قالب تعیین‌شده ارائه بده.\n\n"
                f"ORIGINAL INPUT:\n{request_text}\n\n"
                f"STORY:\n{current_story}"
                )
            )

            editor_output = editor_result.messages[-1].content
            status = extract_status(editor_output)
            score = extract_score(editor_output)

            log_entries.append(
                f"EDITOR REVIEW {round_number + 1}:\n"
                + editor_output
            )

            print(f"Editor status: {status}")
            print(f"Editor score: {score}")

            # Update the best available version.
            if score > best_score:
                best_score = score
                best_story = current_story
                best_title = current_title

            if status == "APPROVED":
                approved = True
                best_story = current_story
                best_title = current_title
                break

            # Stop if the maximum revision count is reached.
            if round_number == MAX_REVISION_ROUNDS:
                print("Maximum revision rounds reached.")
                break

            # Step 3: Author revises the story using editor feedback.
            print(
                f"\n[3/4] Author is revising the story "
                f"(revision {round_number + 1})..."
            )

            revision_result = await author.run(
                task=("پیش‌نویس داستان زیر را با توجه به درخواست اصلی کودک "
                "و بازخورد ویراستار اصلاح کن. تمام خواسته‌ها و محدودیت‌های "
                "درخواست اصلی را رعایت کن و بخش‌های درست داستان را حفظ کن.\n\n"
                f"ORIGINAL INPUT:\n{request_text}\n\n"
                f"ORIGINAL STORY:\n{current_story}\n\n"
                f"EDITOR FEEDBACK:\n{editor_output}"
                )
            )

            current_story = revision_result.messages[-1].content
            current_title = extract_title(current_story)

            log_entries.append(
                f"AUTHOR REVISION {round_number + 1}:\n"
                + current_story
            )

        # Use the approved or highest-scoring available version.
        print("\nSelected story score:", best_score)

        # Step 4: Storyteller improves the selected story for reading aloud.
        print("\n[4/4] Storyteller is preparing the final version...")

        
        target_word_count = int(
            input_data["story_request"]["target_word_count"]
        )

        storyteller_result = await storyteller.run(
            task=(
                "داستان زیر را برای بلندخوانی کودکانه جذاب‌تر کن. "
                "شخصیت‌ها، ترتیب رویدادها، پیام اصلی و پایان را حفظ کن. "
                f"طول داستان نهایی باید حدود {target_word_count} کلمه باشد. "
                "عنوان را جداگانه و با علامت # در ابتدای پاسخ بنویس.\n\n"
                f"APPROVED OR BEST AVAILABLE STORY:\n{best_story}"
            )
        )

        final_story = storyteller_result.messages[-1].content
        final_title = extract_title(final_story)

        # Check the final story length.
        actual_word_count = count_story_words(final_story)
        lower_limit = int(target_word_count * 0.90)
        upper_limit = int(target_word_count * 1.10)

        # Ask the Storyteller to adjust the length if necessary.
        if not lower_limit <= actual_word_count <= upper_limit:
            print(
                f"Story length is outside the target range: "
                f"{actual_word_count} words. Requesting adjustment..."
            )

            adjustment_result = await storyteller.run(
                task=(
                    f"متن داستان زیر {actual_word_count} کلمه دارد، "
                    f"اما تعداد کلمات هدف {target_word_count} است. "
                    f"داستان را به بازه {lower_limit} تا {upper_limit} کلمه "
                    "برسان. اگر کوتاه است، جزئیات و گفت‌وگوهای مرتبط اضافه کن؛ "
                    "اگر بلند است، تکرارها را کاهش بده. "
                    "شخصیت‌ها، رویدادهای اصلی، پیام و پایان را تغییر نده. "
                    "عنوان را نیز حفظ کن.\n\n"
                    f"STORY:\n{final_story}"
                )
            )

            final_story = adjustment_result.messages[-1].content
            final_title = extract_title(final_story)
            actual_word_count = count_story_words(final_story)

        log_entries.append(
            f"TARGET WORD COUNT: {target_word_count}\n"
            f"FINAL WORD COUNT: {actual_word_count}\n"
            f"ACCEPTED RANGE: {lower_limit}-{upper_limit}\n"
            "FINAL STORYTELLER OUTPUT:\n" + final_story
        )

        print(
            f"Final story word count: {actual_word_count} "
            f"(target: {target_word_count})"
        )


        adjustment_result = await storyteller.run(
                task=(
                    f"متن داستان زیر {actual_word_count} کلمه دارد، "
                    f"اما تعداد کلمات هدف {target_word_count} است. "
                    f"داستان را به بازه {lower_limit} تا {upper_limit} کلمه "
                    "برسان. اگر کوتاه است، جزئیات و گفت‌وگوهای مرتبط اضافه کن؛ "
                    "اگر بلند است، تکرارها را کاهش بده. "
                    "شخصیت‌ها، رویدادهای اصلی، پیام و پایان را تغییر نده. "
                    "عنوان را نیز حفظ کن.\n\n"
                    f"STORY:\n{final_story}"
                )
            )

        final_story = adjustment_result.messages[-1].content
        final_title = extract_title(final_story)
        actual_word_count = count_story_words(final_story)

        log_entries.append(
            f"TARGET WORD COUNT: {target_word_count}\n"
            f"FINAL WORD COUNT: {actual_word_count}\n"
            f"ACCEPTED RANGE: {lower_limit}-{upper_limit}\n"
            "FINAL STORYTELLER OUTPUT:\n" + final_story
        )

        print(
            f"Final story word count: {actual_word_count} "
            f"(target: {target_word_count})"
        )



        # Build the exact required output structure.
        child_age = int(input_data["child"]["age"])

        output_data = {
            "story_id": input_data["story_id"],
            "title": final_title,
            "story": final_story,
            "moral": input_data["story_request"]["moral"],
            "age_range": get_age_range(child_age),
        }

        return output_data, log_entries

    finally:
        await model_client.close()


async def main():
    parser = argparse.ArgumentParser(
        description="Multi-Agent Children's Story Generator"
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Path to the input JSON file",
    )

    parser.add_argument(
        "--output",
        required=True,
        help="Path to the output JSON file",
    )

    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    with input_path.open("r", encoding="utf-8") as file:
        input_data = json.load(file)

    output_data, log_entries = await generate_story(input_data)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            output_data,
            file,
            ensure_ascii=False,
            indent=4,
        )

    save_log(log_entries)

    print("\nStory generation completed successfully!")
    print(f"Output saved to: {output_path}")


if __name__ == "__main__":
    asyncio.run(main())
