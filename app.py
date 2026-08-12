import streamlit as st
from src.weather_agent import ask_weather_agent, get_weather, find_city

# -----------------------------
# Page configuration
# -----------------------------
st.set_page_config(
    page_title="SmartWeather",
    page_icon="🌤️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------
# Custom CSS
# -----------------------------
st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
}

/* Header */
.hero {
    text-align: center;
    padding: 25px 10px 20px 10px;
}

.hero-title {
    font-size: 48px;
    font-weight: 700;
    margin-bottom: 5px;
}

.hero-subtitle {
    font-size: 18px;
    opacity: 0.75;
}

/* Search box */
.search-title {
    font-size: 20px;
    font-weight: 600;
    margin-bottom: 8px;
}

/* Weather card */
.weather-card {
    padding: 25px;
    border-radius: 18px;
    border: 1px solid rgba(128,128,128,0.25);
    margin-top: 25px;
    background: rgba(128,128,128,0.05);
}

.location {
    font-size: 28px;
    font-weight: 700;
}

.condition {
    font-size: 18px;
    opacity: 0.75;
    margin-top: 5px;
}

.temperature {
    font-size: 52px;
    font-weight: 700;
    margin: 15px 0;
}

/* Metric cards */
.metric-card {
    padding: 18px;
    border-radius: 15px;
    border: 1px solid rgba(128,128,128,0.2);
    text-align: center;
    background: rgba(128,128,128,0.04);
}

.metric-title {
    font-size: 14px;
    opacity: 0.7;
}

.metric-value {
    font-size: 23px;
    font-weight: 600;
    margin-top: 5px;
}

/* Footer */
.footer {
    text-align: center;
    margin-top: 50px;
    padding: 20px;
    opacity: 0.6;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------
# Header
# -----------------------------
st.markdown("""
<div class="hero">

<div class="hero-title">
🌤️ SmartWeather
</div>

<div class="hero-subtitle">
Your AI-powered live weather assistant
</div>

</div>
""", unsafe_allow_html=True)


# -----------------------------
# Search section
# -----------------------------
st.markdown(
    '<div class="search-title">Ask about the weather</div>',
    unsafe_allow_html=True
)

question = st.text_input(
    "",
    placeholder="Example: What's the weather in Hyderabad?",
    label_visibility="collapsed"
)

search = st.button(
    "🔍 Get Weather",
    use_container_width=True
)


# -----------------------------
# Weather processing
# -----------------------------
if search:

    if not question.strip():

        st.warning("Please enter a city or weather question.")

    else:

        with st.spinner("Checking live weather..."):

            try:

                # Find city
                city = find_city(question)

                if not city or city.upper() == "UNKNOWN":

                    st.warning(
                        "I couldn't identify the city. "
                        "Try asking something like: "
                        "'What's the weather in Hyderabad?'"
                    )

                else:

                    # Get live weather
                    weather = get_weather(city)

                    if "error" in weather:

                        st.error(weather["error"])

                    else:

                        # -----------------------------
                        # Main weather card
                        # -----------------------------
                        st.markdown(
                            f"""
                            <div class="weather-card">

                            <div class="location">
                            📍 {weather["city"]}, {weather["country"]}
                            </div>

                            <div class="condition">
                            {weather["condition"].title()}
                            </div>

                            <div class="temperature">
                            {weather["temperature"]}°C
                            </div>

                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                        st.write("")

                        # -----------------------------
                        # Metrics
                        # -----------------------------
                        col1, col2, col3, col4 = st.columns(4)

                        with col1:

                            st.markdown(
                                f"""
                                <div class="metric-card">

                                <div class="metric-title">
                                🌡️ Feels Like
                                </div>

                                <div class="metric-value">
                                {weather["feels_like"]}°C
                                </div>

                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        with col2:

                            st.markdown(
                                f"""
                                <div class="metric-card">

                                <div class="metric-title">
                                💧 Humidity
                                </div>

                                <div class="metric-value">
                                {weather["humidity"]}%
                                </div>

                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        with col3:

                            st.markdown(
                                f"""
                                <div class="metric-card">

                                <div class="metric-title">
                                💨 Wind Speed
                                </div>

                                <div class="metric-value">
                                {weather["wind_speed"]} m/s
                                </div>

                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        with col4:

                            st.markdown(
                                f"""
                                <div class="metric-card">

                                <div class="metric-title">
                                ☁️ Condition
                                </div>

                                <div class="metric-value">
                                {weather["condition"].title()}
                                </div>

                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                        # -----------------------------
                        # AI explanation
                        # -----------------------------
                        st.write("")
                        st.write("")

                        with st.spinner("Generating AI summary..."):

                            answer = ask_weather_agent(question)

                        st.subheader("🤖 SmartWeather")

                        st.info(answer)

            except Exception as e:

                st.error(f"Something went wrong: {e}")


# -----------------------------
# Footer
# -----------------------------
st.markdown("""
<div class="footer">
Powered by Gemini AI + OpenWeather API
</div>
""", unsafe_allow_html=True)