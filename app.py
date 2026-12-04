import streamlit as st
from pathlib import Path
import pandas as pd

from src.chatbot.assistant import ask_question


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Hospitality AI Assistant",
    page_icon="🏨",
    layout="wide"
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.header("Hospitality Data Platform")

    st.markdown("""
    ### About

    AI assistant for hospitality data analysis.

    **Technologies**
    - Python
    - PostgreSQL
    - Qwen 2.5 1.5B
    - Ollama
    - Streamlit

    **Dataset**
    - 5 properties
    - 20 rooms
    - Period: 2020–2025
    - Synthetic booking data

    **Security**
    - Read-only database connection
    - SQL validation
    """)

    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()


# ==========================================
# MAIN PAGE
# ==========================================

st.title("🏨 Hospitality AI Assistant")

st.caption(
    "Explore hospitality data using natural language."
)

st.info(
    "Ask questions about revenue, occupancy, "
    "bookings, properties and weather conditions."
)


# ==========================================
# CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []


def display_response(response):

    st.markdown(response["answer"])

    st.caption(
        f"Query source: {response['source']}"
    )

    with st.expander("View database results"):

        st.dataframe(
            response["results"],
            hide_index=True
        )

        if len(response["results"]) >= 1000:

            st.warning(
                "Results may be truncated."
            )

    with st.expander("View SQL query"):

        st.code(
            response["query"],
            language="sql"
        )


for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "user":

            st.markdown(message["content"])

        elif "response" in message:

            display_response(message["response"])

        else:

            st.error(message["content"])


# ==========================================
# USER INPUT
# ==========================================

question = st.chat_input(
    "Ask a question about hospitality data..."
)


if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Analysing your question..."):

            try:

                response = ask_question(question)

                display_response(response)

                st.session_state.messages.append({
                    "role": "assistant",
                    "response": response
                })

            except Exception as error:

                error_message = (
                    f"Impossibile elaborare la richiesta: "
                    f"{error}"
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })
# ==========================================
# MACHINE LEARNING RESULTS
# ==========================================

with st.expander("Machine Learning — Occupancy Forecasting"):

    predictions_path = (
        Path(__file__).resolve().parent
        / "data"
        / "processed"
        / "ml"
        / "occupancy_predictions.parquet"
    )

    if predictions_path.exists():

        predictions = pd.read_parquet(predictions_path)

        predictions["date"] = pd.to_datetime(
            predictions["date"]
        )

        st.subheader("Random Forest Model")

        st.caption(
            "Training period: 2020–2024 | "
            "Test period: 2025"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("MAE", "0.2842")
        col2.metric("RMSE", "0.3387")
        col3.metric("R²", "0.1292")

        selected_property = st.selectbox(
            "Select property",
            predictions["property_id"].unique()
        )

        filtered = predictions[
            predictions["property_id"] == selected_property
        ].copy()

        monthly = (
            filtered
            .set_index("date")[
                ["actual_occupancy", "predicted_occupancy"]
            ]
            .resample("MS")
            .mean()
            * 100
        )

        st.subheader("Actual vs Predicted Occupancy (%)")

        st.line_chart(monthly)

        st.dataframe(
            filtered,
            hide_index=True
        )

        st.caption(
            "Historical test-set predictions based on "
            "synthetic booking data and observed weather."
        )

    else:

        st.warning(
            "Predictions dataset not found. "
            "Run the Machine Learning pipeline first."
        )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Hospitality Data & AI Platform | "
    "Portfolio project | Michele Bertini"
)