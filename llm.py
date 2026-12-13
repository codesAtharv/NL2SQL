import os
from groq import Groq

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

RULES = (
    "Write exactly ONE SQLite statement for this schema. Use SELECT to answer questions. "
    "Use INSERT, UPDATE, DELETE, CREATE TABLE, ALTER TABLE or DROP TABLE only when the "
    "user asks to change data or structure. Never write more than one statement. "
    "Return only SQL, no markdown, no explanation.\nSchema:\n"
)


def to_sql(question, schema):
    res = Groq().chat.completions.create(  # reads GROQ_API_KEY
        model=MODEL,
        messages=[
            {"role": "system", "content": RULES + schema},
            {"role": "user", "content": question},
        ],
    )
    text = res.choices[0].message.content or ""
    return text.replace("```sql", "").replace("```", "").strip().rstrip(";")
