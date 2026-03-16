import streamlit as st
import pandas as pd
import speech_recognition as sr
from google import genai
import pyttsx3

# gemini API work
client = genai.Client(api_key="AIzaSyC3r2Fn0n4tJg_rmBHOge9Gl2LvHMPaVoA")

#Loaddataset
data = pd.read_csv("properties.csv")

#texttispeech
engine = pyttsx3.init()

#memory store
if "chat_history" not in st.session_state:
    st.session_state.chat_history = ""


#input as voice
def listen_voice():

    recognizer = sr.Recognizer()

    with sr.Microphone() as source:
        st.write("Please speak now...")
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio)
        return text
    except:
        return "Sorry, I could not understand."


#search by properyty
def search_property(query):

    query = query.lower()

    query = query.replace("one","1")
    query = query.replace("two","2")
    query = query.replace("three","3")

    matches = []

    for index, row in data.iterrows():

        bedroom = str(row["bedrooms"])
        area = row["area"].lower()

        if bedroom in query or area in query:
            matches.append(row)

    return matches[:3]


#LLM use
def get_ai_response(user_text, property_row):

    history = st.session_state.chat_history

    prompt = """
    You are a professional real estate sales agent.
    Speak conversationally and highlight property investment benefits.
    Ask follow-up questions.

    Conversation history:
    """ + history + """

    User: """ + user_text + """
    Assistant:
    """

    if property_row is not None:

        prompt = prompt + " Property available in " + property_row["area"]
        prompt = prompt + " with " + str(property_row["bedrooms"]) + " bedrooms."
        prompt = prompt + " Price is " + str(property_row["price"])
        prompt = prompt + ". Features: " + property_row["features"]

    response = client.models.generate_content(
        model="models/gemini-2.5-flash",
        contents=prompt
    )

    answer = response.text

    st.session_state.chat_history += "\nUser: " + user_text
    st.session_state.chat_history += "\nAssistant: " + answer

    return answer


#streamlit Frontend
st.title("Voice Real Estate Assistant")
st.write("Click the button and ask about property")

col1, col2 = st.columns(2)

with col1:
    start = st.button("Start Talking")

with col2:
    reset = st.button("Reset Conversation")

if reset:
    st.session_state.chat_history = ""
    st.success("Conversation reset")


#voice intract
if start:

    user_query = listen_voice()

    st.write("You said:")
    st.write(user_query)

    property_found = search_property(user_query)

    if property_found:

        st.subheader("Recommended Properties")

        for prop in property_found:

            st.markdown("---")

            st.write("Area:", prop["area"])
            st.write("Bedrooms:", prop["bedrooms"])
            st.write("Price:", prop["price"])
            st.write("Features:", prop["features"])

        main_property = property_found[0]

    else:
        main_property = None

    answer = get_ai_response(user_query, main_property)

    st.write("Assistant response:")
    st.write(answer)

    try:
        engine.say(answer)
        engine.runAndWait()
    except:
        pass


#history show
if st.session_state.chat_history != "":
    st.subheader("Conversation History")
    st.text(st.session_state.chat_history)


#contimue and still working
user_text = st.chat_input("Ask more about the property...")

if user_text:

    property_found = search_property(user_text)

    main_property = property_found[0] if property_found else None

    answer = get_ai_response(user_text, main_property)

    st.write("You:", user_text)
    st.write("Assistant:", answer)

    try:
        engine.say(answer)
        engine.runAndWait()
    except:
        pass