from groq import Groq

client = Groq()

def generate_follow_up_answer(
    ingredients: list,
    user_message: str
) -> str:
    prompt = f"""
You are a food safety assistant.

The user already shared ingredient details earlier.
Now they are asking a follow-up question.

Ingredients:
{", ".join(ingredients)}

User question:
"{user_message}"

Instructions:
- Answer in 2–3 short sentences
- Be polite and practical
- Do NOT repeat ingredient list
- Do NOT give full analysis
- Give a clear yes/no style guidance when possible
"""

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=120
    )

    return completion.choices[0].message.content.strip()
