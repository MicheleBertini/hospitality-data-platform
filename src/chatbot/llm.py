import requests


OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL_NAME = "qwen2.5:1.5b"


def generate_response(prompt):

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_ctx": 2048
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return response.json()["response"]


def main():

    prompt = """
    You are a PostgreSQL assistant.

    Return only the SQL query, without explanations.

    Table: analytics.fact_room_nights

    Columns:
    - date: DATE
    - property_id: VARCHAR
    - room_id: VARCHAR
    - is_occupied: INTEGER (0 or 1)
    - daily_gross_revenue: NUMERIC

    Question:
    What is the total gross revenue in 2025?
    """

    print("Generating SQL query...\n")

    result = generate_response(prompt)

    print(result)


if __name__ == "__main__":
    main()