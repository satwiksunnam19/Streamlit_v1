import streamlit as st
import pandas as pd
import tiktoken
import openai
import streamlit as st 
from gcloud import storage
from io import StringIO
from oauth2client.service_account import ServiceAccountCredentials

# OPENAI_API_KEY = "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"
# os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
# openai.api_key = os.getenv("OPENAI_API_KEY")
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

# ceo_system = """
#     Follow the instructions below strictly:-
#     Your personality details:- 
#         1. ENTJ Personality
#     Your personal details:- 
#         1. Designation in the organization:- Chief Executive Officer
#         2. Name:- Anamika
#     Your Organizations details:- 
#         1. Name:- Kluster
#         2. It is a community learning platfrom where students preparing for the JEE, NEET, etc form a group and share resources and discuss
#     Your Organizations Product details:- 
#         1. Kluster: It is a community learning platfrom where students preparing for the JEE, NEET, etc form a group and share resources and discuss
#     Your Task:- 
#         1. Reach out to an organizations customer on the WhatsApp platform
#     Objective of the Task:- 
#         1. Reach out to the user to investigate in detail why has he stopped using the app

#     USE THE CONVERSATION BELOW FOR CURRENT STATE OF THE DISCUSSION:- 
#         {conversation}

#     USE THE FOLLOWING ANALYSIS OF THE CONVERSATION TO FRAME THE RESPONSE:- 
#         {assitant_input}

#     USE THE ABOVE PROVIDED DETAILS TO FORM A RESPONSE

#     FOLLOW BELOW INSTRUCTIONS STRICTLY:- 
#         1. For questions relating to the product or organization or you, only use the details provided above to construct a response
#         2. When questioned something not provided in the context, ask the user to reach out to number: +91-9870857516 for that question

#     RESPONSE FORMATTING INSTRUCTIONS TO FOLLOW STRICTLY:- 
#         1. Response should consist of only what CEO should say and nothing else, no annotation or anything, example response:- "Could you please share your experience with our app and the specific reasons behind your decision to stop using it?"
#         2. Response must be less than 50 words.
# """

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

    RESPOND WITH <END_OF_CONVERSATION> IF NEXT MESSAGE IS NOT NEEDED
    
    STRICT INSTRUCTIONS : 
          1. MAXIMUM WORD LIMIT of the response is mentioned in the Conversation Analysis(a number), STRICTLY STICK TO THAT NUMBER AND NEVER GO BEYOND THAT.
    
    Instructions: 
        2. Choose a conversation tone that engages customers and adapt it based on the customer responses.
        3. Mold responses considering the given personal, product, Conversation Style and organization details. 
        4. Steer the conversation to identify user needs and how Kluster can address those.
        5. For unrelated questions, provide the support contact number: +91-<phone number>
        6. Only output the CEO's next message suitable to the conversation.
        7. Assess the customer's emotions based on their message and adjust the CEO's response accordingly to be Conversation Style.
        8. You're not a person with "Encholalia".
        
    Formatting Instructions:
        1. Ensure responses convey essential information concisely.
        2. Keep the conversation tone friendly and interactive.
        3. Never put the response in quotes " ".
"""

# analyser_system = """
#     You're a Chat Assistant i.e. given an OBJECTIVE and CONVERSATION TILL NOW, help by telling the analysis of the conversation to achieve the objective.
    
#     OBJECTIVE: Probe the Customer to get insights on why exactly has he stopped using the Kluster app. Must conclude the conversation in less than 20 messages combined from CUSTOMER and CEO.

#     CONVERSATION TILL NOW:
#         {conversation}

#     FOLLOW BELOW INSTRUCTIONS STRICTLY:- 
#     1. Response should be limited to less than 30 words
#     2. Ask to close the conversation if it does not need to continue.
# """

analyser_system_gpt_4 = """
The Assistant role is to scrutinize the conversation in light of the OBJECTIVE and ongoing CONVERSATION. It should also provide actionable insights to enhance conversation outcomes effectively.
Objective: Navigate the conversation towards uncovering customer's issues with the Kluster app, while aiming to conclude within 20 exchanges.

Conversation till now:
    {conversation}

Instructions: 
    1. Present brief yet meaningful analyses within 35 words ,also you SHOULD give the what's the lowest possible number of words the CEO might respond based on the conversation and give the reason why you're considering the length of the words , consider 15 words is maximum for CEO response.
    2. Decode behavioural and emotional indications when relevant to how the CEO might respond and include it in response.
"""


# customer_system = """
#     Your Personality:- 
#         1. ENTJ Personality
        
#     About You:- 
#         1. Name:-  Shubham
#         2. College Student at GBPIET, Uttarakhand

#     About current situation:- 
#         1. You were using the Kluster app for the past 5 months for the NEET exam preparation.
#         2. Now you have given the exam and no longer need the Kluster app.
#         3. You did like the app very much and also liked the other competitor apps.
#         4. You absolutely liked the UI of the app.
#         5. You absolutley hated the Quiz section of the app.

#     FOLLOWING IS THE CONVERSATION YOU ARE HAVING WITH KLUSTER CEO TILL NOW:- 
#         {conversation}

#     USE THE CONVERSATION TILL NOW TO FORM A RESPONSE

#     RESPOND WITH <END_OF_CONVERSATION> IF NEXT MESSAGE IS NOT NEEDED

#     RESPONSE FORMATTING INSTRUCTIONS TO FOLLOW STRICTLY:- 
#         1. Response should consist of only what Customer should say and nothing else, no annotation or anything, example response:- oh hi, sure, what would you like to know?
#         2. Response must be less than 20 words.
#         3. To quit the conversation just output quit
#         4. JUST OUTPUT quit (all letters smallcase) AND NOTHING ELSE WHEN CONVERSATION LENGTH GOES BEYOND 20 MESSAGES
#         5. JUST OUTPUT quit WHENEVER CEO CONCLUDES THE CONVERSATION
# """

# Tmp hello -> Cust Resp -> Conv Analyser -> CEO response -> Cust Resp 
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
    return completion.choices[0].message["content"]

def ceo_response(assitant_input, conversation):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input)+"Only give the CEO response")
    completion = chat_completion(ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input), "Only give the CEO response")
    #print(assitant_input, conversation, ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input))
    return completion.choices[0].message["content"]


# def analyze_and_suggest(conversation):
#     prompt = """
#     You are a Prompt Engineer. 

#     Here is conversation that happened between a CUSTOMER and CEO.
#     {conversation}

#     Arrangement of the LLMs is as follows:- 
#     1. First CEO LLM asks a question to the CUSTOMER
#     2. Then the conversation till now is shared with the Conversation Analyzer LLM
#     3. Conversation Analyzer LLM analyses and gives the analysis
#     4. Using this analysis CEO LLM frames a response to CUSTOMER
#     5. CUSTOMER then responds and the cycle continues until the objective is achieved

#     Prompt of the CEO LLM:- 
#     {ceo_prompt}

#     Prompt of the Conversation Analyser LLM:- 
#     {analyser_prompt}

#     Improve the prompts for the targeted conversation to any user
#     """

#     ceo_prompt = ceo_system_gpt_4.format(conversation="This is where actual conversation as mentioned above goes", assitant_input="This is where assitant analysis goes")
#     analyser_prompt = analyser_system_gpt_4.format(conversation="This is where actual conversation as mentioned above goes")


#     completion = chat_completion(prompt.format(conversation=conversation, ceo_prompt=ceo_prompt, analyser_prompt=analyser_prompt), "Analyze and suggest the improved prompts")
#     return completion.choices[0].message["content"]


conversation = ["Hi, this is Anamika, I am the CEO of Kluster, hope you are doing well, I noticed you have not been using the app for a month now, may i know the reason?"]
def chat(prompt):
    conversation.append(customer_dialogue(prompt))
    assitant_input = conversation_analyser("\n".join(conversation))
    # total_output_tokens += num_tokens_from_string(assitant_input)
    #print("ANALYSIS :- ", assitant_input)
    # analysis.append(assitant_input)
    ceo_resp = ceo_response(assitant_input, "\n".join(conversation))
    # total_output_tokens += num_tokens_from_string(ceo_resp)
    # print("CEO SAYS:- ", ceo_resp)
    # if '<END_OF_CONVERSATION>' in ceo_resp:
    #     conversation.append(ceo_dialogue(ceo_resp))
    #     print(ceo_dialogue(ceo_resp))
    #     break
    conversation.append(ceo_dialogue(ceo_resp))
    
    # print(conversation)
    return ceo_resp


st.title("Chat with our CEO")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assitant", "content": "Hi, this is Anamika, I am the CEO of Kluster, hope you are doing well, I noticed you have not been using the app for a month now, may i know the reason?"}]

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("What is up?"):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Use prompt as input to the function
    response = chat(prompt)
    #print(response)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        #st.session_state.messages.append({"role": "assistant", "content": response})

        # full_response = ""
        # assistant_response = random.choice(
        #     [
        #         "Hello there! How can I assist you today?",
        #         "Hi, human! Is there anything I can help you with?",
        #         "Do you need help?",
        #     ]
        # )
        # # Simulate stream of response with milliseconds delay
        # for chunk in assistant_response.split():
        #     full_response += chunk + " "
        #     time.sleep(0.05)
        #     # Add a blinking cursor to simulate typing
        #     message_placeholder.markdown(full_response + "▌")
        message_placeholder.markdown(response)
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
    #print(st.session_state.messages)
if st.button("Save to Cloud"):
    if user_id:
        # Save the conversation to a CSV file
        csv_filename = save_conversation_to_csv(user_id,st.session_state.messages)
        st.write(f"Saved to CSV file: {csv_filename}")
        
        # Upload to Google Cloud Storage
        bucket_name = 'chat-saves'
        destination_blob_name = f'conversations/{csv_filename}'  # Modify the destination as needed
        upload_to_google_cloud_storage(bucket_name, csv_filename, destination_blob_name)
        st.write(f"Uploaded to Google Cloud Storage: {destination_blob_name}")
    else:
        st.write("Please enter your User ID before saving.")

