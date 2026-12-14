
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="EventMate", page_icon="🎉")
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #eef2ff, #fce7f3);
}

h1 {
    color: #5b21b6;
    text-align: center;
}

h2, h3 {
    color: #7c3aed;
}

.stButton > button {
    background-color: #7c3aed;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
}

.stButton > button:hover {
    background-color: #5b21b6;
    color: white;
}
</style>
""", unsafe_allow_html=True)
st.subheader("🔐 EventMate Login")

user_type = st.selectbox(
    "Select Login Type",
    ["Student", "Organizer"]
)

username = st.text_input("Enter Username")
password = st.text_input("Enter Password", type="password")

if st.button("Login"):
    if username.strip() and password.strip():
        st.session_state["logged_in"] = True
        st.session_state["user_type"] = user_type
        st.success(f"Welcome {user_type}!")
        st.rerun()
    else:
        st.warning("Please enter username and password.")
    if not st.session_state.get("logged_in", False):
        st.stop()
st.title("🎉 EventMate")

st.markdown(
    "<h3 style='text-align:center;'>"
    "Your Smart AI Event Planning Assistant ✨"
    "</h3>",
    unsafe_allow_html=True
)

st.info("Discover events • Register • Get suggestions • Plan events")
st.image(
    "event_images/event_collection.png",
    caption="Explore Events with EventMate",
    use_container_width=True
)
st.caption("Your Personal AI Event Planning Assistant")



import pandas as pd

events = pd.read_csv("events.csv")

st.subheader("📅 Upcoming Events")

for index, event in events.iterrows():
    with st.container(border=True):
        st.markdown(f"### 🎉 {event['event_name']}")
        

        col1, col2 = st.columns(2)

        with col1:
            st.write("📅 Date:", event["date"])
            st.write("⏰ Time:", event["time"])

        with col2:
            st.write("📍 Venue:", event["venue"])
            st.write("🏷️ Category:", event["category"])

        st.write(event["description"])


import datetime

st.subheader("📝 Register for an Event")

with st.form("registration_form"):

    name = st.text_input("Enter your name")

    email = st.text_input("Enter your email")

    event_name = st.selectbox(
        "Choose an event",
        events["event_name"].tolist()
    )

    submitted = st.form_submit_button("Register Now")

    if submitted:

        if name.strip() and email.strip():

            registration = pd.DataFrame([{
                "name": name,
                "email": email,
                "event_name": event_name,
                "registration_date": datetime.date.today().isoformat()
            }])

            registration.to_csv(
                "registrations.csv",
                mode="a",
                header=False,
                index=False
            )

            st.success("Registration successful! 🎉")

        else:
            st.warning("Please enter your name and email.")


# Connect to Gemini
try:
    api_key = st.secrets["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)
except Exception:
    st.error("Please check your Gemini API key in secrets.toml.")

    st.stop()

# Chat instructions

event_information = events.to_string(index=False)

instructions = f"""
You are EventMate, a friendly event planning assistant.

Your job is to help users with:
1. College fests
2. Workshops
3. Seminars
4. Parties
5. Event registration
6. Event planning

Here are the available event details:

{event_information}

IMPORTANT RULES:
- Answer questions using the event details above.
- If someone asks how to register, explain that they can use the Registration Form on the website.
- Tell users to enter their name, email and select an event.
- Never say you don't have registration information.
- Give correct dates, times and venues.
- Suggest events based on user interests.
- Give short and friendly answers.
- Never invent event details.
- If information is unavailable, say:
  "Sorry, I don't have that information."
"""


# Store conversation
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User input
user_input = st.chat_input("Ask EventMate anything...")

if user_input:
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("EventMate is thinking..."):
            try:
                history = [
                    types.Content(
                        role="user" if m["role"] == "user" else "model",
                        parts=[types.Part.from_text(text=m["content"])]
                    )
                    for m in st.session_state.messages
                ]

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=instructions
                    )
                )

                answer = response.text or "Sorry, I couldn't generate a reply."
                st.write(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as e:
                st.error(f"Something went wrong: {e}")

st.subheader("🎯 Plan Your Event")

event_type = st.selectbox(
    "Select event type",
    ["College Fest", "Workshop", "Seminar", "Party"],
    key="plan_event"
)

people = st.number_input(
    "Number of participants",
    min_value=10,
    max_value=10000,
    value=100
)

budget = st.number_input(
    "Your total budget (₹)",
    min_value=1000,
    value=10000,
    step=1000
)

if st.button("Create Event Plan"):

    prompt = f"""
    Create a simple event plan for a {event_type}.
    Participants: {people}
    Total budget: Rs. {budget}

    Include:
    1. Event checklist
    2. Budget breakdown
    3. Event schedule

    Keep the answer short and clear.
    Do not exceed the given budget.
    """

    with st.spinner("Creating your event plan..."):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            st.markdown(response.text)

        except Exception as e:
            st.error(f"Planning error: {e}")
            st.subheader("✅ Event Preparation Checklist")
   

tasks = [
    "Select event venue",
    "Prepare event budget",
    "Arrange food and refreshments",
    "Invite participants",
    "Arrange sound and decorations",
    "Prepare event schedule",
    "Arrange volunteers",
    "Check all equipment"
]

completed = 0

for i, task in enumerate(tasks):
    if st.checkbox(task, key=f"event_task_{i}"):
        completed += 1

st.progress(completed / len(tasks))

st.write(f"Completed: {completed}/{len(tasks)} tasks")


st.subheader("💡 Find Events Based on Your Interests")

interest = st.selectbox(
    "What are you interested in?",
    ["College Fest", "Workshop", "Party", "Seminar"])

if st.button("Suggest Events"):

    matching_events = events[
        events["category"].str.contains(
            interest,
            case=False,
            na=False
        )
    ]

    if not matching_events.empty:
        st.success("Here are your suggested events!")

        for index, event in matching_events.iterrows():
            st.write("🎉", event["event_name"])
            st.write("Date:", event["date"])
            st.write("Venue:", event["venue"])
    else:
        st.info("Sorry, no matching events found.")
        st.subheader("📋 View Event Registrations")

if st.button("Show Registrations"):
    registrations = pd.read_csv("registrations.csv")

    if not registrations.empty:
        st.dataframe(registrations)
        st.success(
            f"Total Registrations: {len(registrations)}"
        )
    else:
        st.info("No registrations yet.")
        st.subheader("📥 Download Registrations")

registrations = pd.read_csv("registrations.csv")

st.download_button(
    label="Download Registration Data",
    data=registrations.to_csv(index=False),
    file_name="eventmate_registrations.csv",
    mime="text/csv"
)
st.subheader("📊 EventMate Dashboard")

registrations = pd.read_csv("registrations.csv")

col1, col2, col3 = st.columns(3)

col1.metric("Total Events", len(events))
col2.metric("Registrations", len(registrations))
col3.metric("Categories", events["category"].nunique())
st.subheader("🔍 Search Events")

search = st.text_input("Enter event name")

if search:
    results = events[
        events["event_name"].str.contains(
            search, case=False, na=False
        )
    ]

    if not results.empty:
        st.dataframe(results)
    else:
        st.warning("No matching events found.")
        st.subheader("➕ Add a New Event")

with st.form("add_event_form"):
    new_name = st.text_input("Event Name")
    new_date = st.date_input("Event Date")
    new_time = st.text_input("Event Time")
    new_venue = st.text_input("Event Venue")
    new_description = st.text_area("Event Description")

    new_category = st.selectbox(
        "Event Category",
        ["College Fest", "Workshop", "Party", "Seminar"]
    )

    add_event = st.form_submit_button("Add Event")

    if add_event:
        if new_name.strip() and new_venue.strip():
            new_event = pd.DataFrame([{
                "event_name": new_name,
                "date": new_date.isoformat(),
                "time": new_time,
                "venue": new_venue,
                "description": new_description,
                "category": new_category
            }])

            new_event.to_csv(
                "events.csv",
                mode="a",
                header=False,
                index=False
            )

            st.success("New event added successfully! 🎉")
        else:
            st.warning("Please enter the event name and venue.")
            st.subheader("🗑️ Delete an Event")

current_events = pd.read_csv("events.csv")

if not current_events.empty:
    selected_event = st.selectbox(
        "Choose an event to delete",
        current_events["event_name"].tolist(),
        key="delete_event"
    )

    if st.button("Delete Event"):
        updated_events = current_events[
            current_events["event_name"] != selected_event
        ]

        updated_events.to_csv("events.csv", index=False)

        st.success("Event deleted successfully! 🎉")
        st.rerun()
else:
    st.info("No events available to delete.")

