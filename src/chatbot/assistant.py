import re
import unicodedata
from decimal import Decimal
from numbers import Integral, Real

import sqlglot
from sqlglot import exp

from src.chatbot.llm import generate_response
from src.chatbot.database import execute_query


# ==========================================
# DATABASE KNOWLEDGE
# ==========================================

DATABASE_CONTEXT = """
You are a PostgreSQL assistant.

Generate exactly one SELECT query.
Return only SQL.
Do not invent tables or columns.
Do not use CTEs or subqueries.

Available tables:

analytics.fact_room_nights:
- date: DATE
- property_id: VARCHAR
- room_id: VARCHAR
- booking_id: VARCHAR, nullable
- booking_channel: VARCHAR, nullable
- is_occupied: INTEGER (0 or 1)
- number_of_guests: INTEGER
- daily_gross_revenue: NUMERIC
- temperature_max: FLOAT
- temperature_min: FLOAT
- precipitation_mm: FLOAT

analytics.dim_property:
- property_id: VARCHAR
- property_name: VARCHAR
- city: VARCHAR

analytics.dim_room:
- room_id: VARCHAR
- property_id: VARCHAR
- room_name: VARCHAR
- max_guests: INTEGER
- base_price: NUMERIC

analytics.dim_date:
- date: DATE
- year: INTEGER
- month: INTEGER
- quarter: INTEGER
- day: INTEGER
- day_of_week: INTEGER
- month_start: DATE
- is_weekend: INTEGER

Known database values:

Cities:
- Milan (Milano in Italian)
- Novara

Properties:
- P001: Country House, Novara
- P002: Garden Residence, Novara
- P003: Rural Retreat, Novara
- P004: Urban Stay, Milan
- P005: City Residence, Milan

Booking channels:
- Airbnb
- Booking
- Google

Geographical rules:
- Always filter cities using dim_property.city.
- Never use property_name to filter cities.
- Translate Milano to Milan in SQL filters.
- Always apply geographical filters requested by the user.
- Only join tables necessary to answer the question.

Business rules:
- One fact row represents one room and one night.
- Data covers 2020 through 2025.
- Booking data is synthetic.
- Revenue is gross revenue allocated to stay dates.
- Occupancy rate is AVG(is_occupied) * 100.
- Count bookings with COUNT(DISTINCT booking_id).
- Guest nights are SUM(number_of_guests).
- ADR is revenue divided by occupied room nights.
- RevPAR is revenue divided by available room nights.

Instructions:
- Never apply date filters unless explicitly requested.
- If no period is specified, use all available years.
- Join dim_property when property names are required.
- Use meaningful column aliases.
- Round monetary results to two decimal places.
- Never generate INSERT, UPDATE, DELETE or DROP.
- Always use table aliases when joining tables.
- Always qualify column names with their table alias.
- Avoid unnecessary JOIN operations.
- Do not group results by month or year unless requested.
- For total revenue, use SUM(daily_gross_revenue).
- For revenue in a specific year, use the fact table only.
Mandatory SQL rules:

- Milan is stored as 'Milan', never 'Milano'.
- Novara is stored as 'Novara'.
- ADR must be calculated as:
  SUM(f.daily_gross_revenue)
  / NULLIF(SUM(f.is_occupied), 0).
- RevPAR must be calculated as:
  SUM(f.daily_gross_revenue)
  / NULLIF(COUNT(*), 0).
- Never calculate ADR using only SUM(revenue).
- June through August corresponds to months 6, 7, 8.
Example:

Question: Quali sono i ricavi lordi del 2024?

SQL:
SELECT ROUND(SUM(f.daily_gross_revenue), 2) AS total_revenue
FROM analytics.fact_room_nights AS f
WHERE EXTRACT(YEAR FROM f.date) = 2024;
"""


# ==========================================
# SQL SAFETY CONFIGURATION
# ==========================================

ALLOWED_TABLES = {
    "fact_room_nights",
    "dim_property",
    "dim_room",
    "dim_date"
}

ALLOWED_FUNCTIONS = {
    "SUM", "AVG", "COUNT", "MIN", "MAX",
    "ROUND", "EXTRACT", "CAST", "COALESCE",
    "NULLIF", "DATE_TRUNC", "TIMESTAMP_TRUNC",
    "CASE", "IF",
    "AND", "OR", "NOT",
    "BETWEEN", "IN",
    "LIKE", "ILIKE"
}


# ==========================================
# PREDEFINED SQL QUERIES
# ==========================================

PREDEFINED_QUERIES = {

    "total_revenue": """
        SELECT
            ROUND(SUM(daily_gross_revenue), 2)
                AS total_revenue
        FROM analytics.fact_room_nights;
    """,

    "occupancy_rate": """
        SELECT
            ROUND(AVG(is_occupied) * 100, 2)
                AS occupancy_rate
        FROM analytics.fact_room_nights;
    """,

    "total_bookings": """
        SELECT
            COUNT(DISTINCT booking_id)
                AS total_bookings
        FROM analytics.fact_room_nights;
    """,

    "best_property": """
        SELECT
            p.property_name,
            ROUND(SUM(f.daily_gross_revenue), 2)
                AS total_revenue
        FROM analytics.fact_room_nights AS f

        JOIN analytics.dim_property AS p
            ON f.property_id = p.property_id

        GROUP BY p.property_id, p.property_name
        ORDER BY total_revenue DESC
        LIMIT 1;
    """,

    "adr": """
        SELECT
            ROUND(
                SUM(daily_gross_revenue)
                / NULLIF(SUM(is_occupied), 0),
                2
            ) AS adr
        FROM analytics.fact_room_nights;
    """,

    "revpar": """
        SELECT
            ROUND(
                SUM(daily_gross_revenue)
                / NULLIF(COUNT(*), 0),
                2
            ) AS revpar
        FROM analytics.fact_room_nights;
    """,

    "guest_nights": """
        SELECT
            SUM(number_of_guests) AS guest_nights
        FROM analytics.fact_room_nights;
    """,

    "weather_occupancy": """
        SELECT
            CASE
                WHEN precipitation_mm > 0
                THEN 'Rainy'
                ELSE 'Dry'
            END AS weather_condition,

            ROUND(AVG(is_occupied) * 100, 2)
                AS occupancy_rate

        FROM analytics.fact_room_nights

        GROUP BY weather_condition
        ORDER BY weather_condition;
    """
}


# ==========================================
# QUESTION RECOGNITION
# ==========================================

QUESTION_PATTERNS = {

    "total_revenue": [
        "ricavo lordo complessivo",
        "ricavi lordi complessivi",
        "ricavi totali",
        "qual e il ricavo lordo complessivo",
        "quali sono i ricavi totali",
        "quanto abbiamo incassato in totale",
        "quanto abbiamo guadagnato in totale"
    ],

    "occupancy_rate": [
        "tasso di occupazione",
        "tasso di occupazione complessivo",
        "qual e il tasso di occupazione complessivo",
        "qual e il tasso medio di occupazione",
        "occupazione media",
        "occupancy rate"
    ],

    "total_bookings": [
        "numero di prenotazioni",
        "prenotazioni totali",
        "quante prenotazioni ci sono",
        "quante prenotazioni ci sono in totale",
        "qual e il numero totale di prenotazioni"
    ],

    "best_property": [
        "quale struttura ha generato piu ricavi",
        "quale struttura ha fatturato di piu",
        "quale struttura ha incassato di piu",
        "struttura con maggiori ricavi"
    ],

    "adr": [
        "adr",
        "qual e l adr",
        "qual e il valore dell adr",
        "ricavo medio per camera occupata"
    ],

    "revpar": [
        "revpar",
        "qual e il revpar",
        "ricavo medio per camera disponibile"
    ],

    "guest_nights": [
        "guest nights",
        "pernottamenti totali",
        "pernottamenti degli ospiti",
        "quanti pernottamenti ci sono stati"
    ],

    "weather_occupancy": [
        "occupazione per condizione meteo",
        "occupazione nei giorni piovosi e asciutti",
        "confronta occupazione con e senza pioggia",
        "confronta l occupazione nei giorni piovosi e asciutti"
    ]
}


def normalize_question(question):

    question = question.lower()

    question = unicodedata.normalize("NFD", question)

    question = "".join(
        char for char in question
        if not unicodedata.combining(char)
    )

    question = re.sub(r"[^\w\s]", " ", question)

    return " ".join(question.split())


def identify_intent(question):

    normalized = normalize_question(question)

    for intent, patterns in QUESTION_PATTERNS.items():

        if normalized in patterns:
            return intent

    return None


# ==========================================
# AI SQL GENERATION
# ==========================================

def generate_sql(question):

    prompt = f"""
{DATABASE_CONTEXT}

Question:
{question}

SQL:
"""

    response = generate_response(prompt)

    match = re.search(
        r"```(?:sql)?\s*(.*?)```",
        response,
        re.DOTALL | re.IGNORECASE
    )

    if match:
        response = match.group(1)

    return response.strip()


# ==========================================
# SQL VALIDATION
# ==========================================

def validate_sql(query):

    statements = sqlglot.parse(
        query,
        read="postgres"
    )

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL statement is allowed."
        )

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise ValueError(
            "Only SELECT queries are allowed."
        )

    if (
        statement.find(exp.CTE)
        or statement.find(exp.Subquery)
    ):
        raise ValueError(
            "CTEs and subqueries are not allowed."
        )

    if (
        statement.args.get("into")
        or statement.args.get("locks")
    ):
        raise ValueError(
            "SELECT INTO and locking queries are not allowed."
        )

    tables = list(statement.find_all(exp.Table))

    if not tables:
        raise ValueError(
            "The query must use an analytical table."
        )

    for table in tables:

        if (
            table.db != "analytics"
            or table.name not in ALLOWED_TABLES
            or table.catalog
        ):
            raise ValueError(
                f"Table not allowed: {table.sql()}"
            )

    for function in statement.find_all(exp.Func):

        if isinstance(function, exp.Anonymous):
            name = function.name.upper()
        else:
            name = function.sql_name().upper()

        if name not in ALLOWED_FUNCTIONS:
            raise ValueError(
                f"Function not allowed: {name}"
            )

    return statement.sql(dialect="postgres")


# ==========================================
# NUMBER FORMATTING
# ==========================================

def format_number(value, decimals=2):

    formatted = f"{value:,.{decimals}f}"

    return formatted.translate(
        str.maketrans({
            ",": ".",
            ".": ","
        })
    )


def format_currency(value):

    return f"{format_number(value)} €"


def format_percentage(value):

    return f"{format_number(value)}%"


# ==========================================
# DETERMINISTIC ANSWERS
# ==========================================

def format_predefined_answer(intent, results):

    row = results.iloc[0]

    if intent == "total_revenue":

        return (
            "Il ricavo lordo complessivo è di "
            f"{format_currency(row['total_revenue'])}."
        )

    if intent == "occupancy_rate":

        return (
            "Il tasso di occupazione complessivo è del "
            f"{format_percentage(row['occupancy_rate'])}."
        )

    if intent == "total_bookings":

        return (
            "Il numero totale di prenotazioni è pari a "
            f"{format_number(row['total_bookings'], 0)}."
        )

    if intent == "best_property":

        return (
            "La struttura che ha generato più ricavi è "
            f"{row['property_name']}, con un ricavo lordo "
            f"di {format_currency(row['total_revenue'])}."
        )

    if intent == "adr":

        return (
            "Il ricavo medio per camera occupata (ADR) è di "
            f"{format_currency(row['adr'])}."
        )

    if intent == "revpar":

        return (
            "Il ricavo medio per camera disponibile "
            "(RevPAR) è di "
            f"{format_currency(row['revpar'])}."
        )

    if intent == "guest_nights":

        return (
            "Il numero complessivo di pernottamenti "
            "degli ospiti è pari a "
            f"{format_number(row['guest_nights'], 0)}."
        )

    if intent == "weather_occupancy":

        lines = [
            "Tasso di occupazione per condizione meteo:"
        ]

        for _, record in results.iterrows():

            condition = (
                "Giorni piovosi"
                if record["weather_condition"] == "Rainy"
                else "Giorni senza precipitazioni"
            )

            occupancy = format_percentage(
                record["occupancy_rate"]
            )

            lines.append(
                f"- {condition}: {occupancy}"
            )

        return "\n".join(lines)

    return format_generic_answer(results)


def format_generic_answer(results):

    if len(results) == 1:

        row = results.iloc[0]

        lines = ["Risultati dell'interrogazione:"]

        for column, value in row.items():

            label = column.replace("_", " ").capitalize()

            if value is None:
                formatted = "Non disponibile"

            elif isinstance(value, Integral):
                formatted = format_number(value, 0)

            elif isinstance(value, (Real, Decimal)):
                formatted = format_number(value)

            else:
                formatted = str(value)

            lines.append(
                f"- {label}: {formatted}"
            )

        return "\n".join(lines)

    return (
        f"La query ha restituito {len(results)} righe. "
        "Consulta la tabella dei risultati per i dettagli."
    )


# ==========================================
# HYBRID CHATBOT
# ==========================================

def ask_question(question):

    intent = identify_intent(question)

    if intent is not None:

        query = PREDEFINED_QUERIES[intent].strip()

        source = "Predefined SQL"

    else:

        query = generate_sql(question)

        source = "AI-generated SQL"

    query = validate_sql(query)

    results = execute_query(query)

    if results.empty or results.isna().all().all():

        answer = "Nessun risultato disponibile."

    elif intent is not None:

        answer = format_predefined_answer(
            intent,
            results
        )

    else:

        answer = format_generic_answer(results)

    return {
        "query": query,
        "results": results,
        "answer": answer,
        "source": source
    }


# ==========================================
# TERMINAL INTERFACE
# ==========================================

def main():

    print("=" * 50)
    print("HOSPITALITY AI ASSISTANT")
    print("Hybrid Text-to-SQL Chatbot")
    print("Powered by Qwen and PostgreSQL")
    print("=" * 50)

    print("\nType 'exit' to close the chatbot.")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:

            print("Chatbot closed.")

            break

        if not question:
            continue

        try:

            response = ask_question(question)

            print("\n--- QUERY SOURCE ---")
            print(response["source"])

            print("\n--- GENERATED SQL ---")
            print(response["query"])

            print("\n--- DATABASE RESULTS ---")
            print(
                response["results"]
                .head(20)
                .to_string(index=False)
            )

            if len(response["results"]) >= 1000:

                print(
                    "Warning: results may be truncated."
                )

            print("\n--- ANSWER ---")
            print(response["answer"])

        except Exception as error:

            print(f"\nError: {error}")


if __name__ == "__main__":
    main()