import streamlit as st
import os 
import re 
import pandas as pd 
from gcloud import storage
from io import StringIO
from oauth2client.service_account import ServiceAccountCredentials
OPENAI_API_KEY = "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"
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
from langchain.chat_models import ChatOpenAI


credentials_dict= {
    "type": "service_account",
    "project_id": "round-logic-390012",
    "private_key_id": "b4492859ae8a742390b5f8c9a78628b58e2c26f1",
    "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQDEbSNCSwXG7Ko3\n1ZTi+5kb4e89U1rB1ML6wBheDPc8VYRhq7p4aMfZhykCEsFcpD6KUVJIqjCGKvz7\nhfdVToXnNyriQnCYqwrecMkEgmFXlaxEWgdj4JI0dXWyWMPeHjgkhuaXd2Z286zS\nNiqX2jYhv0Mk6OXA6YvIDmFK+71Y0f4h+fNZij7ZGuBuUO3EcLz5/Trny+Vxdm3e\nU0zG6dlhSX/oFgfWPwQWPKA1FwOStUCQ0+Kfda8xDZqKMhiiyl+CDnubgAXnWjuO\n+YDQyutS3viZMikh5X+PdbUME8v4Dw4rE03oWNiy2tgttwfIrZHBoBscGZXg22P4\nE68yU7gTAgMBAAECggEAMbEYd+dp1Tq/DzP5n/idccfVEbMaJSoRj4T0RSrLixhp\nTpo2qMp9MIM4dR1QjILCjZRoGBjyAKc0a98mxI6CYo16zFWZjY3LyJ1IxVrEjHdB\nZuNNtk80PZAvj8hT+Me1VUxJXq0mn1Yi9OUeHl9mTWBI+Lfwk76hjaFRrLoF20eH\nKNqwIkKtlnXeI8lS/vnktqMkECFJ6kK90v89aopPRvXHCns6HGxYfKQF/CtlsgHV\nilSBhVXJnnzQnDGlKnf7w4ZyQQirUq+4vGD6/R9DT63w1nB5grNRHNNAJRv4H3jv\nwM8s0f8pHbJ3Wy5JwLxzdHH56vLGXEV+1JBJ2nQdxQKBgQDgh8XiRMbnnSM7Gq0S\nWebbuSlf1dunRM08rRLlGAv2dIKXh954Fjs9PxdFg3GBX1p94GeXO3exx3VD5gCc\nexFhOHJ04CCo80PAARjap7WK5pAxj+Iid1gtGs7zEyjiRm5uPi0AQ4krz0xlf7RD\n0cPIfeqKRJ9r8zdbaKozVbZBZwKBgQDf9PtgTPpfu3Rj3vhkD+0dXRYd3NMVEgXv\njNB0Ahi93uMeMsVQXwQ/wdZnXC8KnwPGNv8HwTvuYmaUP/aifC5mtpZLIIatbtNg\n2Q4juxhZm1wKc9tRX6TVYiPZ+Cy5umGlZy8M5+Dh4EQrXUTUbImqH0Ey2uEAjdc/\ntLkJL/EMdQKBgQDEVLSp5+3tNTBLTEYuF8KQOtZ84GmTV8wG1GgDPwWm2bYffkT/\nyKDAK1zUAd3MfG6KRyEN0ogVQg29825xZgOKeWtL23dzhFOnns321FMgQ/+t9tyL\nusO1nQ186zICugdyCpga9PMLBdcNoZ8k9lU2CTR+9wZXxHKRUXISNU6K3QKBgBK9\ngTtxtZHFMdwZkFdvLbxDSdJ94/vjYjPFaLwMYN2ihQbF4NT03nonUjWb9SPCYqJ3\nf6e6d7Ve7o6BO7YlBgz6QmFO+3YPzAhSoWhEA6mb4nvNbhDFHBnu+GkI51UzT3Bz\nzfAahyrfhVTLnTLZUju2GdKTljhhph1ilgk6xcTxAoGBAKoAYD7wkSQK7mPpUTQ6\ntOydVcVH1G4Et49oYmdkIxHKqd+KWvDVWz87HY3ZQJmHPebVC8Slx7xTtl97emZr\nYoqeMr1o9fiZw9tmTiqtNGGaSuoupwfMn8ovyI+6CYenb6gGkSH5HsXKpLz4Y0JI\nZ0cKh4l1HztcB17Ce/aXCTfU\n-----END PRIVATE KEY-----\n",
    "client_email": "gcs-file-upload@round-logic-390012.iam.gserviceaccount.com",
    "client_id": "118055850177887620412",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
    "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/gcs-file-upload%40round-logic-390012.iam.gserviceaccount.com",
    "universe_domain": "googleapis.com"
  }
  
credentials = ServiceAccountCredentials.from_json_keyfile_dict(credentials_dict)

# Create a Google Cloud Storage client
client = storage.Client(credentials=credentials, project='round-logic-390012') 

# Function to upload a file to Google Cloud Storage
def upload_to_google_cloud_storage(bucket_name, source_file_name, destination_blob_name):
    bucket = client.get_bucket(bucket_name)
    blob = bucket.blob(destination_blob_name)
    blob.upload_from_filename(source_file_name)


def list_csv_files_with_user_id(user_id):
    client = storage.Client(credentials=credentials, project='round-logic-390012')
    bucket = client.get_bucket('chat-saves')
    blobs = list(bucket.list_blobs(prefix='conversations/'))
    
    csv_files = [blob.name for blob in blobs if re.match(r'conversations/conversation_' + user_id + r'_\d+\.csv', blob.name)]
    
    return csv_files

# Function to read CSV data from Google Cloud Storage
def read_csv_from_google_cloud_storage(bucket_name, source_blob_name):
    bucket = client.get_bucket(bucket_name)
    blob = bucket.blob(source_blob_name)
    content = blob.download_as_string()
    return content.decode("utf-8")

conversation_stages = {
    "1": "Introduction : Start by introducing yourself and your company and also determine yourself a conversation tone and make the customer engaging",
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
        "Introduction: Start the conversation by introducing yourself and your company and also determine yourself a conversation tone and make the customer engaging",
    ),
    use_tools=False,
    product_catalog="about_company_and_product.txt",
)

from ceo_gpt import CEOGPT
# Sidebar - let user choose model, show total cost of current conversation, and let user clear the current conversation
st.sidebar.title("Settings")
model_options = ["gpt-3.5-turbo", "gpt-4"]  # Add more models if needed
st.sidebar.write("Choose a model:")

selected_model = st.sidebar.selectbox("Select a model:", model_options)
st.session_state.selected_model = selected_model

counter_placeholder = st.sidebar.empty()

# Map model names to OpenAI model IDs
model_mapping = {
    "gpt-3.5-turbo": "1",
    "gpt-4": "2"  # Replace with actual model IDs
}

model_id = model_mapping[selected_model]

# Initialize Streamlit session state variables
if 'llm_convo' not in st.session_state:
    st.session_state.llm_convo = ChatOpenAI(temperature=1.0, model=model_id, top_p=0.3, frequency_penalty=2, presence_penalty=2)

if 'ceo_agent' not in st.session_state:
    st.session_state.ceo_agent = CEOGPT.from_llm(st.session_state.llm_convo, verbose=False, **config)

if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []

# Seed the agent at the start of the session
if 'agent_seeded' not in st.session_state:
    ceo_agent = st.session_state.ceo_agent
    ceo_agent.seed_agent()
    ceo_agent.step()
    st.session_state.agent_seeded = False  # Mark the agent as seeded
    initial_response = ceo_agent.conversation_history[-1]
    initial_response = re.sub(r"<END_OF_TURN>", "", initial_response)  # Remove <END_OF_TURN>
    st.session_state.conversation_history.append(("CEO", initial_response))  # Add the CEO's initial response

def save_conversation_to_csv(user_id, conversation_history):
    data = {"Role": [], "Message": []}
    
    for role, message in conversation_history:
        data["Role"].append(role)
        data["Message"].append(message)
    
    df = pd.DataFrame(data)
    
    # Save the DataFrame to a CSV file
    csv_filename = f"conversation_{user_id}.csv"
    df.to_csv(csv_filename, index=False)
    
    return csv_filename

# Input field for users to provide their identifier
user_id = st.text_input("Enter Your User ID:")

st.title("Chat with CEO")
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

if st.button("Save to Cloud"):
    if user_id:
        # Save the conversation to a CSV file
        csv_filename = save_conversation_to_csv(user_id, st.session_state.conversation_history)
        st.write(f"Saved to CSV file: {csv_filename}")
        bucket_name = 'chat-saves'
        destination_blob_name = f'conversations/{csv_filename}'  # Modify the destination as needed
        upload_to_google_cloud_storage(bucket_name, csv_filename, destination_blob_name)
        st.write(f"Uploaded to Google Cloud Storage: {destination_blob_name}")
    else:
        st.write("Please enter your User ID before saving.")

# Your Streamlit "Read and Append from Cloud" button code here
if st.button("Read and Append from Cloud"):
    if user_id:
        # List CSV files with the user's ID
        csv_files = list_csv_files_with_user_id(user_id)
        
        for csv_file in csv_files:
            # Read CSV data directly from Google Cloud Storage
            csv_data = read_csv_from_google_cloud_storage('chat-saves', csv_file)
            
            # Create a DataFrame from the CSV data
            df = pd.read_csv(StringIO(csv_data))
            
            # Append CSV data to the conversation history
            conversation_data = df[["Role", "Message"]].values.tolist()
            st.session_state.conversation_history.extend(conversation_data)
            
            st.write(f"Appended data from {csv_file} to the conversation history.")
    else:
        st.write("Please enter your User ID before reading and appending.")

for role, message in st.session_state.conversation_history:
    if role == "You":
        st.write("You:", message)
    elif role == "CEO":
        st.write(message)
