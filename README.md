# Multi-Agent Personalized Children's Storytelling System

## Project Overview
### Dynamic Story Length Control

The system includes an automatic story length validation and adjustment mechanism.

- The requested word count is read dynamically from the input JSON file.
- The Storyteller generates the final story based on the requested length.
- The system counts the words in the generated story.
- An acceptable range of ±10% around the target word count is defined.
- If the story length falls outside this range, the Storyteller receives one additional request to adjust it.
- The final word count and target range are recorded in the interaction log.

This feature helps the system follow the user's requested story length more accurately while preserving the main plot, characters, moral message, and ending.

This project is a multi-agent system developed using Microsoft AutoGen. It generates personalized children's stories based on the child's age, interests, favorite character, and story preferences.

The system uses three specialized AI agents:

- **Author:** Creates the initial story based on the input information.
- **Editor:** Evaluates the story and provides feedback for improvement.
- **Storyteller:** Converts the selected story into an engaging version suitable for reading aloud.

## System Architecture

The system follows a sequential multi-agent workflow:

1. The input JSON file is loaded.
2. The Author generates the initial story.
3. The Editor reviews the story and assigns a score.
4. If revision is required, the Author improves the story based on the Editor's feedback.
5. The system allows a maximum of two revision rounds.
6. The best available version is selected.
7. The Storyteller prepares the final version.
8. The final result is saved as a JSON file.

## Technologies Used

- Python 3.10+
- Microsoft AutoGen AgentChat
- AutoGen OpenAI Model Client
- AvalAI API
- python-dotenv

## Project Structure

```text
project/
├── agents/
│   ├── __init__.py
│   ├── author.py
│   ├── editor.py
│   └── storyteller.py
├── prompts/
│   ├── author_prompt.txt
│   ├── editor_prompt.txt
│   └── storyteller_prompt.txt
├── examples/
│   ├── inputs/
│   └── outputs/
├── logs/
├── config.py
├── main.py
├── input.json
├── output.json
├── requirements.txt
├── README.md
├── report.md
├── .env.example
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd YOUR_REPOSITORY_NAME
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## API Configuration

Create a `.env` file in the project root directory and add your AvalAI API key:

```env
AVALAI_API_KEY=your_api_key_here
```

Never upload your actual API key or `.env` file to GitHub.

## Running the Application

Run the system using:

```bash
python main.py --input input.json --output output.json
```

To run an example:

```bash
python main.py --input examples/inputs/input_02.json --output examples/outputs/output_02.json
```

## Input Format

The input JSON contains:

- `story_id`: Unique story identifier.
- `child`: Child's personal preferences and reading level.
- `story_request`: Story theme, moral, setting, target word count, required elements, and excluded content.

## Output Format

The generated JSON contains:

- `story_id`
- `title`
- `story`
- `moral`
- `age_range`

## Revision Management

The Editor evaluates stories based on age appropriateness, coherence, creativity, input requirements, and content safety.

The system supports a maximum of two revision rounds. If the story is not approved within the allowed rounds, the best available version is selected based on its evaluation score.

## Interaction Logs

Agent interactions and execution information are saved in the `logs/` directory for debugging and evaluation.

## Example Tests

Three example inputs and their corresponding outputs are included in the `examples/` directory.
### Revision Cycle Test

The revision cycle was tested separately using an intentionally incomplete story draft.

- First Editor review: NEEDS_REVISION (25/100)
- Author revision: Completed successfully
- Second Editor review: APPROVED (96/100)

The complete interaction log is available at:

`logs/revision_cycle_test.txt`

Run the test with:

```bash
python test_editor_revision.py

## Author

Developed as part of the LLM Agents course assignment.