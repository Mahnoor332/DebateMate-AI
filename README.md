# DebateMate AI ⚖️
An AI-based argumentation practice tool.

## Problem
Many students want to practise debating but do not always have a partner or quick feedback.

## Features
- Choose your own debate topic and side (For or Against)
- Choose an AI opponent: Friendly Coach, Tough Skeptic or Fair Judge
- 4-round debate with counter-arguments and follow-up questions
- Scores out of 10 for Evidence, Reasoning and Critical Thinking
- Logical fallacy detection with a tip for improvement
- Final report with a score chart

## Tech Stack
- Python, Streamlit, Pandas
- Groq API (OpenAI-compatible client)
- Model: `openai/gpt-oss-120b`

## AI Technique
Prompt engineering. One prompt runs the debate and a second prompt scores each argument in JSON format. No custom model was trained and no training dataset was used.

## How to Run
1. Download this repository.
2. Install the libraries:
   ```
   pip install streamlit openai pandas
   ```
3. Create the file `.streamlit/secrets.toml` and add your key:
   ```
   GROQ_API_KEY = "your-key-here"
   ```
4. Start the app:
   ```
   streamlit run app.py
   ```

## Limitations
- The scoring prompt does not receive the debate topic.
- Scores can change between runs.
- The "Strengths" and "To Improve" text in the report is fixed.

## Future Work
- Send the topic to the scoring prompt.
- Generate personalised strengths and improvements.

## Links
- Live app: https://debatemate-ai-inztklheegxxgue3bhtpbp.streamlit.app/

