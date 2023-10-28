import streamlit as st
import random
import time

import streamlit as st
import pandas as pd
import tiktoken
import openai
import streamlit as st 
from gcloud import storage
from io import StringIO
from oauth2client.service_account import ServiceAccountCredentials

openai.api_key = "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"

def num_tokens_from_string(string, encoding_name="cl100k_base") -> int:
    """Returns the number of tokens in a text string."""
    encoding = tiktoken.get_encoding(encoding_name)
    num_tokens = len(encoding.encode(string))
    return num_tokens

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
    try:
        bucket = client.get_bucket(bucket_name)
        blob = bucket.blob(destination_blob_name)
        blob.upload_from_filename(source_file_name)
        print(f"Uploaded {source_file_name} to {destination_blob_name} successfully.")
    except Exception as e:
        print(f"Error uploading file to Google Cloud Storage: {e}")

def save_conversation_to_csv(user_id, conversation_history):
    roles = [message['role'] for message in conversation_history]
    messages = [message['content'] for message in conversation_history]
    
    data = {"Role": roles, "Message": messages}
    
    df = pd.DataFrame(data)
    
    # Save the DataFrame to a CSV file
    csv_filename = f"conversation_{user_id}.csv"
    df.to_csv(csv_filename, index=False)
    
    return csv_filename

# Input field for users to provide their identifier
user_id = st.text_input("Enter Your User ID:")

total_input_tokens = 0
total_output_tokens = 0

ceo_system_gpt_4 = """
    Designation: CEO
    Name: Anamika
    Organization: Kluster - a cutting-edge learning platform for competitive exam preparation.
    Product: Kluster app - a platform encouraging group-based learning and interaction.
    Task: Connect with an inactive user via WhatsApp and reflect on the factors contributing to his/her inactivity.
    Objective: Secure ideas to enhance the appeal and efficacy of the Kluster app by understanding the inactive user's perspective.
    Conversation Style : Emoji Enthusiast, Positive Vibes , Active Listener, Authenticity Champion, Empathy Advocate,  Clarity Seeker
    Current Conversation Details:
        {conversation}

    Conversation Analysis:
        {assitant_input}
        
    Analyze the current conversation details then decide whether it's situation to IF NEXT MESSAGE IS NOT NEEDED RESPOND WITH <END_OF_CONVERSATION> 

    Instructions: 
        1. Mold responses considering the given personal, product, and organization details. 
        2. Steer the conversation to identify user needs and how Kluster can address those.
        3. For unrelated questions, provide the support contact number: +91-phone-number
        4. Only output the CEO's next message suitable to the conversation 
        5. Assess the customer's emotions based on their message and adjust the CEO's response accordingly to be Conversation Style.
    
    Formatting Instructions:
        1. Ensure responses convey essential information concisely.
        2. Keep the conversation tone friendly and interactive.
        3. Limit responses within 20 words.
        4. Never put the response in quotes " ".
"""

analyser_system_gpt_4 = """
The Assistant role is to scrutinize the conversation in light of the OBJECTIVE and ongoing CONVERSATION. It should also provide actionable insights to enhance conversation outcomes effectively.
Objective: Navigate the conversation towards uncovering customer's issues with the Kluster app, while aiming to conclude within 20 exchanges.

Conversation till now:
    {conversation}

Instructions: 
    1. Present brief yet meaningful analyses within 30 words and also SHOULD give the what's the lowest possible number of words the CEO might respond based on the conversation, consider 15 words is maximum for CEO response.
    2. Decode behavioural and emotional indications when relevant to how the CEO might respond.
"""

def ceo_dialogue(dialogue):
    return "CEO:- " + dialogue

def customer_dialogue(dialogue):
    return "CUSTOMER:- " + dialogue

def chat_completion(system, user):
    # gpt-3.5-turbo
    completion = openai.ChatCompletion.create(
            model="gpt-4",
            temperature=1,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ]
        )
    return completion

def conversation_analyser(conversation):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(analyser_system_gpt_4.format(conversation=conversation)+"Analyse and tell what should be done next?")
    completion = chat_completion(analyser_system_gpt_4.format(conversation=conversation), "Analyse and tell what should be done next?")
    print(analyser_system_gpt_4.format(conversation=conversation))
    return completion.choices[0].message["content"]

def ceo_response(assitant_input, conversation):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input)+"Only give the CEO response")
    completion = chat_completion(ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input), "Only give the CEO response")
    print(assitant_input, conversation, ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input))
    return completion.choices[0].message["content"]

st.title("Simple chat")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
    ceo_message = "Hi, this is Anamika, I am the CEO of Kluster, hope you are doing well. I noticed you have not been using the app for a month now. May I know the reason?"
    st.session_state.messages.append({"role": "assistant", "content": ceo_dialogue(ceo_message)})

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


def chat(prompt):
    conversation_ended = False
    st.session_state.messages.append({"role": "user", "content": customer_dialogue(prompt)})
    conversation = [message["content"] for message in st.session_state.messages]
    conversation_ended = False
    assistant_input= conversation_analyser("\n".join(conversation))
    ceo_resp = ceo_response(assistant_input, "\n".join(conversation))
    if '<END_OF_CONVERSATION>' in ceo_resp:
        ceo_resp = ceo_dialogue(ceo_resp)
        conversation_ended = True

    # Add the assistant's response to the conversation
    st.session_state.messages.append({"role": "assistant", "content": ceo_dialogue(ceo_resp)})

    print(conversation)
    # Notify if the conversation has ended
    if conversation_ended:
        st.session_state.messages.append({"role": "assistant", "content": "Conversation is ended!"})
    return ceo_resp

# Accept user input
if prompt := st.chat_input("What is up?"):
    # Add user message to chat history
    #st.session_state.messages.append({"role": "user", "content": customer_dialogue(prompt)})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        assistant_response = chat(prompt)
        # Simulate stream of response with milliseconds delay
        for chunk in assistant_response.split():
            full_response += chunk + " "
            time.sleep(0.05)
            # Add a blinking cursor to simulate typing
            message_placeholder.markdown(full_response + "▌")
        message_placeholder.markdown(full_response)
    # Add assistant response to chat history
    #st.session_state.messages.append({"role": "assistant", "content": full_response})
user_random=random.randint(10,89376559)
if st.button("Save to Cloud"):
    if user_id:
        # Save the conversation to a CSV file
        csv_filename = save_conversation_to_csv(user_id+str(user_random),st.session_state.messages)
        st.write(f"Saved to CSV file: {csv_filename}")
        
        # Upload to Google Cloud Storage
        bucket_name = 'chat-saves'
        destination_blob_name = f'conversations/{csv_filename}'  # Modify the destination as needed
        upload_to_google_cloud_storage(bucket_name, csv_filename, destination_blob_name)
        st.write(f"Uploaded to Google Cloud Storage: {destination_blob_name}")
    else:
        st.write("Please enter your User ID before saving.")
