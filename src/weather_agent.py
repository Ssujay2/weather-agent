import os
import requests
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env")

if not OPENWEATHER_API_KEY:
    raise ValueError("OPENWEATHER_API_KEY not found in .env")


llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    google_api_key=GEMINI_API_KEY
)


def extract_text(response):
    content = response.content

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts = []

        for item in content:
            if isinstance(item, str):
                parts.append(item)

            elif isinstance(item, dict):
                text = item.get("text")

                if text:
                    parts.append(text)

        return "".join(parts).strip()

    return str(content).strip()


def clean_city(city):
    """Clean Gemini's city response."""

    city = city.strip()

    # Remove quotes
    city = city.replace('"', "").replace("'", "")

    # Remove common unwanted prefixes
    prefixes = [
        "City:",
        "city:",
        "The city is",
        "The city is:",
        "Location:",
        "location:"
    ]

    for prefix in prefixes:
        if city.startswith(prefix):
            city = city[len(prefix):].strip()

    # If Gemini returned multiple lines, use first line
    city = city.split("\n")[0].strip()

    return city


def get_weather(city):
    """Get live weather from OpenWeather."""

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(
            url,
            params=params,
            timeout=10
        )

        print("HTTP Status:", response.status_code)

        response.raise_for_status()

        data = response.json()

        return {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature": data["main"]["temp"],
            "feels_like": data["main"]["feels_like"],
            "humidity": data["main"]["humidity"],
            "condition": data["weather"][0]["description"],
            "wind_speed": data["wind"]["speed"]
        }

    except requests.exceptions.HTTPError:

        if response.status_code == 401:
            return {
                "error": "Invalid OpenWeather API key."
            }

        if response.status_code == 404:
            return {
                "error": f"Could not find weather for '{city}'."
            }

        return {
            "error": f"Weather API error: {response.status_code}"
        }

    except requests.exceptions.RequestException as e:

        return {
            "error": f"Could not connect to weather service: {e}"
        }


def find_city(question):
    """Use Gemini to extract only the location."""

    prompt = f"""
Extract the location from this weather question.

Question:
{question}

Rules:
- Return ONLY the city name.
- Do not return explanations.
- Do not return punctuation.
- Do not return words such as 'weather', 'city', or 'location'.
- If the user says Bangalore, return Bangalore.
- If the user says Bengaluru, return Bengaluru.
- If the user says New York City, return New York City.
- If there is no city, return UNKNOWN.

Answer:
"""

    response = llm.invoke(prompt)

    city = clean_city(extract_text(response))

    return city


def ask_weather_agent(question):
    """Complete AI weather agent."""

    city = find_city(question)

    if not city or city.upper() == "UNKNOWN":
        return "Please enter a city name, for example: Weather in Hyderabad."

    print("Detected city:", city)

    weather = get_weather(city)

    if "error" in weather:
        return weather["error"]

    final_prompt = f"""
You are SmartWeather, a helpful AI weather assistant.

Answer the user's question using ONLY the live weather data.

User question:
{question}

Live weather data:
City: {weather["city"]}, {weather["country"]}
Temperature: {weather["temperature"]}°C
Feels like: {weather["feels_like"]}°C
Condition: {weather["condition"]}
Humidity: {weather["humidity"]}%
Wind speed: {weather["wind_speed"]} m/s

Give a short, natural answer.

Do not invent weather information.
"""

    response = llm.invoke(final_prompt)

    return extract_text(response)


if __name__ == "__main__":

    print("=" * 50)
    print("SmartWeather Agent")
    print("=" * 50)

    while True:

        question = input(
            "\nAsk about the weather (or type 'exit'): "
        )

        if question.lower().strip() == "exit":
            print("Goodbye!")
            break

        try:
            answer = ask_weather_agent(question)

            print("\nSmartWeather:")
            print(answer)

        except Exception as e:
            print("\nError:", e)