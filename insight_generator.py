import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_insight(question, result):

    prompt = f"""
You are a business data analyst.

The user asked:
{question}

The SQL query produced this result:
{result.to_string(index=False)}

Analyze the result and provide a concise business insight.

Rules:
1. Explain the most important finding.
2. Mention relevant numbers.
3. Do not invent information.
4. Only use information present in the result.
5. Keep the explanation to 2-3 sentences.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()


if __name__ == "__main__":

    import pandas as pd

    test_result = pd.DataFrame({
        "product_name": [
            "Laptop",
            "Headphones",
            "Shoes"
        ],
        "revenue": [
            65000,
            6000,
            4500
        ]
    })

    question = "Which product generated the highest revenue?"

    insight = generate_insight(
        question,
        test_result
    )

    print("\nBusiness Insight:")
    print(insight)