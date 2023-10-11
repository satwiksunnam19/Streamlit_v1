import streamlit as st
import os 
import re 
import uuid
import pandas as pd 
import sqlite3 
OPENAI_API_KEY = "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"
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
from langchain.chat_models import ChatOpenAI

conversation_stages = {
    "1": "Introduction : Start by introducing yourself and your company. Be polite and respectful while keeping the tone of the conversation friendly.",
    "2": "Leaving_Analysis : Discuss the reasons or issues why the customer is not using the app.",
    "3": "Need_Analysis : Ask open-ended questions to uncover the reasons why the customer is not using the app. Listen carefully to their responses and take notes.",
    "4": "Getting Feedback : Get feedback from the user, which can be about any issues they faced while using the app.",
    "5": "Close: Thank the user by proposing a possible next step. This could be a resolution to the problem or issue faced by the user. Ensure to summarize what has been discussed and reiterate the issues faced by the user.",
    "6": "Need_Clarity : If the user's issue is not clear and understandable, ask the user to clarify the issue.",
    "7": "Escaping_User: If the user is not giving feedback and trying to deviate from the feedback, try to nudge the user once to get feedback.",
}

# Agent characteristics - can be modified
config = dict(
    ceo_name="Satwik Sunnam",
    company_name="MBRDI",
    company_business="Develop apps that are helpful for students preparing for national examinations",
    conversation_purpose="To know why the customer has stopped using the app",
    conversation_history=[],
    conversation_type="chatting",
    conversation_style="Emoji Enthusiast, Positive Vibes, Active Listener, Authenticity Champion, Empathy Advocate, Clarity Seeker",
    conversation_stage=conversation_stages.get(
        "1",
        "Introduction: Start the conversation by introducing yourself and your company. Be polite and respectful while keeping the tone of the conversation professional.",
    ),
    use_tools=False,
    product_catalog="about_company_and_product.txt",
)

from ceo_gpt import CEOGPT

if 'ceo_agent' not in st.session_state:
    st.session_state.ceo_agent = CEOGPT.from_llm(st.session_state.llm_convo, verbose=False, **config)

if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []

# Seed the agent at the start of the session
if 'agent_seeded' not in st.session_state:
    ceo_agent = st.session_state.ceo_agent
    ceo_agent.seed_agent()
    ceo_agent.step()
    st.session_state.agent_seeded = True  # Mark the agent as seeded
    initial_response = ceo_agent.conversation_history[-1]
    initial_response = re.sub(r"<END_OF_TURN>", "", initial_response)  # Remove <END_OF_TURN>
    st.session_state.conversation_history.append(("CEO", initial_response))  # Add the CEO's initial response

# Sidebar - let user choose model, show total cost of current conversation, and let user clear the current conversation
st.sidebar.title("ChatBot Settings")
model_options = ["gpt-3.5-turbo", "gpt-4"]  # Add more models if needed
st.sidebar.write("Choose a model:")

selected_model = st.sidebar.selectbox("Select a model:", model_options)
st.session_state.selected_model = selected_model

# Map model names to OpenAI model IDs
model_mapping = {
    "gpt-3.5-turbo": "1",
    "gpt-4": "2"  # Replace with actual model IDs
}
model_id = model_mapping[selected_model]

# Initialize Streamlit session state variables
if 'llm_convo' not in st.session_state:
    st.session_state.llm_convo = ChatOpenAI(temperature=1.0, model=model_id, top_p=0.3, frequency_penalty=2, presence_penalty=2, max_tokens=60)

model_id = model_mapping[selected_model]

def initialize_database(user_id):
    conn = sqlite3.connect(f'mydatabase_{user_id}.db')
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS conversations (id INTEGER PRIMARY KEY, role TEXT, message TEXT)')
    conn.commit()
    conn.close()


# Input field for users to provide their identifier
user_id = st.text_input("Enter Your User ID:")
st.markdown("## Please remember your User ID and don't create new one everytime.", unsafe_allow_html=True)
if user_id:
    # Initialize the user's database using the provided user ID
    initialize_database(user_id)
# Function to save the conversation to the user's database
def save_conversation_to_database(user_id, conversation_history):
    conn = sqlite3.connect(f'mydatabase_{user_id}.db')
    cursor = conn.cursor()
    
    for role, message in conversation_history:
        cursor.execute('INSERT INTO conversations (role, message) VALUES (?, ?)', (role, message))
    
    conn.commit()
    conn.close()

# Function to retrieve and display data from a user's database
def retrieve_and_display_data(user_id):
    conn = sqlite3.connect(f'mydatabase_{user_id}.db')
    cursor = conn.cursor()
    
    # Execute an SQL query to retrieve data (adjust the query as needed)
    cursor.execute('SELECT role, message FROM conversations')
    
    # Fetch the data
    data = cursor.fetchall()
    
    conn.close()
    
    # Display the retrieved data
    st.header(f"Retrieved Data from SQLite Database for User {user_id}")
    for row in data:
        role, message = row
        if role == "You":
            st.write("You:", message)
        elif role == "CEO":
            st.write("CEO:", message)

unique_id = str(uuid.uuid4())
st.title("CEO Chatbot")
st.markdown("## Enter 'q' to quit the conversation.", unsafe_allow_html=True)

user_input = st.text_input("You:")

if st.button("Send"):
    if user_input:
        if user_input.lower() == "q":
            st.session_state.conversation_history = []  # Reset the conversation history
            ceo_agent = st.session_state.ceo_agent
            ceo_agent.seed_agent()  # Reseed the agent for a new session
            ceo_agent.step()
            st.session_state.conversation_history.append(("CEO", ceo_agent.conversation_history[-1]))  # Add the CEO's initial response
        else:
            ceo_agent = st.session_state.ceo_agent
            ceo_agent.human_step(user_input)
            ceo_agent.step()
            ai_response = ceo_agent.conversation_history[-1]
            ai_response = re.sub(r"<END_OF_TURN>", "", ai_response)
            st.session_state.conversation_history.append(("You", user_input))
            st.session_state.conversation_history.append(("CEO", ai_response))

# Add a "Save to Database" button
if st.button("Save to Database"):
    if user_id:
        save_conversation_to_database(user_id, st.session_state.conversation_history)
        st.write(f"Saved to database: mydatabase_{user_id}.db")
    else:
        st.write("Please enter your User ID before saving.")

# Add a button to retrieve and display the data
if st.button("Retrieve Data from Database"):
    if user_id:
        retrieve_and_display_data(user_id)
    else:
        st.write("Please enter your User ID before retrieving data.")

for role, message in st.session_state.conversation_history:
    if role == "You":
        st.write("You:", message)
    elif role == "CEO":
        st.write("CEO:", message)
