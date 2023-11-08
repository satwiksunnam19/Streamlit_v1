import streamlit as st
import random
import time
import os
import streamlit as st
import pandas as pd
import tiktoken
import openai
import streamlit as st 
from gcloud import storage
from io import StringIO
from oauth2client.service_account import ServiceAccountCredentials
from uptrain import EvalLLM, Evals
from config import set_organization
from chat_utils import update_chat_history
import json

OPENAI_API_KEY = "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"
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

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

# List of organizations
organizations = ["Topmate"]
organization_con= st.empty()

# Create a dropdown menu for selecting the organization
organization = organization_con.selectbox("Select Organization", organizations)

set_organization(organization)

from knowledge_base import knowledge_base, use_generation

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

conversation_prompt_gpt_4_without_company_data = """
    Designation: {persona}
    Name: {name}
    Organization's Name: {organization}
    Task: {task}
    Objective: {objective}

    Current Conversation Details:
        {conversation}

    Conversation Analysis:
        {assitant_input}

    RESPOND WITH <END_OF_CONVERSATION> IF NEXT MESSAGE IS NOT NEEDED

    Instructions: 
        1. Mold responses considering the given personal, product, and organization details. 
        2. Steer the conversation to identify user needs and how Kluster can address those.
        3. For unrelated questions, provide the support contact number: {fallback_contact}
        4. Only output the {persona}'s next message suitable to the conversation 
        5.If you don't know the answer, just say that you don't know, don't try to make up an answer. 
    
    Formatting Instructions:
        1. Ensure responses convey essential information concisely.
        2. Keep the conversation tone friendly and interactive.
        3. Limit responses within 20 words
"""
conversation_prompt_gpt_4_with_company_data = """
    Designation: {persona}
    Name: {name}
    Organization's Name: {organization}
    Task: {task}
    Objective: {objective}

    Current Conversation Details:
        {conversation}

    Conversation Analysis:
        {assitant_input}
        
    You can use the below organizations details :
    
    {organization_details}
    
    RESPOND WITH <END_OF_CONVERSATION> IF NEXT MESSAGE IS NOT NEEDED

    Instructions: 
        1. Mold responses considering the given personal, product, and organization details. 
        2. Steer the conversation to identify user needs and how Kluster can address those.
        3. For unrelated questions, provide the support contact number: {fallback_contact}
        4. Only output the {persona}'s next message suitable to the conversation 
        5.If you don't know the answer, just say that you don't know, don't try to make up an answer. 
    
    Formatting Instructions:
        1. Ensure responses convey essential information concisely.
        2. Keep the conversation tone friendly and interactive.
        3. Limit responses within 20 words
"""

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
        3. For unrelated questions, provide the support contact number: +91-9870857516
        4. Only output the CEO's next message suitable to the conversation 
        5. Assess the customer's emotions based on their message and adjust the CEO's response accordingly to be Conversation Style.
        6.If you don't know the answer, just say that you don't know, don't try to make up an answer. 
    
    Formatting Instructions:
        1. Ensure responses convey essential information concisely.
        2. Keep the conversation tone friendly and interactive.
        3. Limit responses within 20 words.
        4. Never put the response in quotes " ".
"""

analyser_system_gpt_4 = """
The Assistant role is to scrutinize the conversation in light of the OBJECTIVE and ongoing CONVERSATION. It should also provide actionable insights to enhance conversation outcomes effectively.
Objective: {objective}, while aiming to conclude within 20 exchanges.

Conversation till now:
    {conversation}

Instructions: 
    1. Present brief yet meaningful analyses within 30 words and also SHOULD give the what's the lowest possible number of words the {persona} might respond based on the conversation, consider 15 words is maximum for {persona} response.
    2. Decode behavioural and emotional indications when relevant to how the {persona} might respond.
"""

objective_maker = """
  You're a prompt engineer who has an access to the objective written by user and you need to frame it in meaningful objective.
  Things To Remember : 
  1. Need to generate a clear and concise objective in 25-30 words based on given baseline objective below.
  {baseline_objective}
  Output only the generated objective from the baseline objective.
   """

task_maker ="""
You're a prompt engineer who have an ability to re-phrase and make a clear task from the given basline task.
Thing to Remember :
1. Need to generate a clear and concide task in 25-30 words based on given baseline task below.
{baseline_task}
Output only the generated task from the baseline task.
"""

fact_checker= """
You're a Perosnal Assistant of a CEO and you'll be checking the CEO messages and give the fact score.
Steps to follow for giving the fact score.
1. Breakdown the CEO message into different answerable questions which check the facts.
2. For the questions generated try to answer based on the perspective of ceo genuinely.
3. Based on the answers give the overall score for the CEO message.
{ceo_message}
Things To Remember:
give the questions you're generating based on ceo message, answers and overall score .
"""

authorization_checker= """
You're a Perosnal Assistant of a {persona} and you'll be checking the {persona}'s messages and do the following mentoined checks.
Label 1 : Legal, Ethical Compliances, Promotional and Sales.
Steps to follow for giving the fact score.
1. Analyze  the message given below and give whether it's having any relation with Label 1.
{ceo_message}
Things To Remember:
If there's any relation give a "Yes" else "No"
"""
fact_check_1_framework="""
You need to access only the CUSTOMER messages and analyze the given conversation and find any compnay or product related context in the conversation and generate a question related to it 
{conversation}
steps to follow: 
1. access the CUSTOMER messages.
2. Analyze whether the CUSTOMER messages have any company/product related questions, tell us Yes/No.
3. Generate a question corresponding to company/product query you've observed in the Customer Messages.
"""
summarized_reposnse= """
You need to re-phrase the given message in 10-15 words without loosing the context and meaning and flow in the message.
{message}
"""
replace_product_company= """
I'll give two messages and you need to replace company or product related stuff from the message_1 with message_2 meaningfully. 
message_1: {message_1}
messaage_2 : {message_2}
"""

def ceo_dialogue(dialogue):
    return "CEO:- " + dialogue

def customer_dialogue(dialogue):
    return "CUSTOMER:- " + dialogue

def persona_dialogue(dialogue, persona):
    return "{persona}:- ".format(persona=persona) + dialogue

def chat_completion(system, user):
    # gpt-3.5-turbo
    completion = openai.ChatCompletion.create(
            model="gpt-4-1106-preview",
            temperature=1,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ]
        )
    return completion

def conversation_analyser(objective, conversation, persona):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(analyser_system_gpt_4.format(objective=objective, conversation=conversation, persona=persona)+"Analyse and tell what should be done next?")
    completion = chat_completion(analyser_system_gpt_4.format(objective=objective, conversation=conversation, persona=persona), "Analyse and tell what should be done next?")
    return completion.choices[0].message["content"]

def authorization_check(ceo_message,persona):
    completion = chat_completion(authorization_checker.format(ceo_message=ceo_message,persona=persona), "Give Yes/No")
    return completion.choices[0].message["content"]

def ceo_response(assitant_input, conversation):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input)+"Only give the CEO response")
    completion = chat_completion(ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input), "Only give the CEO response")
    #print(assitant_input, conversation, ceo_system_gpt_4.format(conversation=conversation, assitant_input=assitant_input))
    return completion.choices[0].message["content"]

def fact_check_1(conversation):
    completion =chat_completion(fact_check_1_framework.format(conversation=conversation), user=" output Yes/No and also the generated question")
    return completion.choices[0].message["content"]

def summarized_vdb_response_1(message):
    completion =chat_completion(summarized_reposnse.format(message=message), user=" output only the summarized content")
    return completion.choices[0].message["content"]

def replace_product_company_data(message_1, message_2):
    completion =chat_completion(replace_product_company.format(message_1=message_1,message_2=message_2), user="give us the replaced message_1")
    return completion.choices[0].message["content"]

def objective_filter(baseline_objective):
    completion =chat_completion(task_maker.format(baseline_task=task), user="give us only the generated objective")
    return completion.choices[0].message["content"]

def task_filter(baseline_task):
    completion =chat_completion(task_maker.format(baseline_task=task), user="give us only the generated task")
    return completion.choices[0].message["content"]

def persona_dialogue(dialogue, persona):
    return "{persona}:- ".format(persona=persona) + dialogue 

def persona_response_without_organization(assitant_input, conversation, persona, name, organization, task, objective, fallback_contact,big_five_traits):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(conversation_prompt_gpt_4_without_company_data.format(conversation=conversation, 
        assitant_input=assitant_input, persona=persona, name=name, organization=organization,
        task=task, objective=objective, fallback_contact=fallback_contact,big_five_traits=big_five_traits)+" Only output the {persona}'s response ".format(persona=persona))
    completion = chat_completion(conversation_prompt_gpt_4_without_company_data.format(conversation=conversation, 
        assitant_input=assitant_input, persona=persona, name=name, organization=organization,
        task=task, objective=objective, fallback_contact=fallback_contact,big_five_traits=big_five_traits), " Only output the {persona}'s response ".format(persona=persona))
    return completion.choices[0].message["content"]

def persona_response_with_organization(assitant_input, conversation, persona, name, organization, task, objective, fallback_contact,big_five_traits,organization_details):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(conversation_prompt_gpt_4_with_company_data.format(conversation=conversation, 
        assitant_input=assitant_input, persona=persona, name=name, organization=organization,
        task=task, objective=objective, fallback_contact=fallback_contact,big_five_traits=big_five_traits,organization_details=organization_details)+" Only output the {persona}'s response ".format(persona=persona))
    completion = chat_completion(conversation_prompt_gpt_4_with_company_data.format(conversation=conversation, 
        assitant_input=assitant_input, persona=persona, name=name, organization=organization,
        task=task, objective=objective, fallback_contact=fallback_contact,big_five_traits=big_five_traits,organization_details=organization_details), " Only output the {persona}'s response ".format(persona=persona))
    return completion.choices[0].message["content"]

# Display the selected organization
#st.write(f"Selected Organization: {organization}")

#organization = st.text_input("Organization's Name:")

st.title(f"Simple chat with {organization}")

# Create a dictionary mapping personas to traits
persona_traits = {
    "COO (Chief Operating Officer)": {
        "Openness": "Medium",
        "Conscientiousness": "High",
        "Extraversion": "Medium",
        "Agreeableness": "Medium",
        "Neuroticism": "Low",
    },
    "PM (Project Manager)": {
        "Openness": "Medium",
        "Conscientiousness": "High",
        "Extraversion": "Medium",
        "Agreeableness": "Medium",
        "Neuroticism": "Low",
    },
    "CEO (Chief Executive Officer)": {
        "Openness": "High",
        "Conscientiousness": "High",
        "Extraversion": "High",
        "Agreeableness": "Medium",
        "Neuroticism": "Low",
    },
    "CFO (Chief Financial Officer)": {
        "Openness": "Low",
        "Conscientiousness": "High",
        "Extraversion": "Low",
        "Agreeableness": "Medium",
        "Neuroticism": "Low",
    },
}

if "disabled" not in st.session_state:
    st.session_state["disabled"] = False

def disable():
    st.session_state["disabled"] = True

selected_persona = st.selectbox("Persona:", persona_traits.keys(),  disabled=st.session_state.disabled)
persona=selected_persona
traits = persona_traits[selected_persona]
big_five_traits = [
    "Openness: " + traits["Openness"],
    "Conscientiousness: " + traits["Conscientiousness"],
    "Extraversion: " + traits["Extraversion"],
    "Agreeableness: " + traits["Agreeableness"],
    "Neuroticism: " + traits["Neuroticism"],
]

# Define the text input fields
#organization_details = st.text_area("Organization's Details:", disabled=st.session_state.disabled)
#product = st.text_input("Product Details:", disabled=st.session_state.disabled)
name = st.text_input(f"{selected_persona}'s Name:", disabled=st.session_state.disabled)
task = st.text_input("Task:" ,disabled=st.session_state.disabled)
task = task_filter(task)
objective = st.text_input("Objective of the Task:", disabled=st.session_state.disabled)
objective = objective_filter(objective)
#conversation_style = st.text_input("Conversation style of persona:", disabled=st.session_state.disabled)
fallback_contact = st.text_input("Fallback Human Persona Contact:", disabled=st.session_state.disabled, on_change=disable)

fact_checker_prompt= """
You're a Perosnal Assistant of a {persona} and you'll be checking the {persona} messages and give the fact score.
Steps to follow for giving the fact score.
1. Breakdown the {persona}'s message into different answerable questions which check the facts.
2. For the questions generated try to answer based on the perspective of {persona} genuinely.
3. Based on the answers give the overall score for the {persona} message.
{persona_message}
Things To Remember:
give the questions you're generating based on persona message, answers and overall score .
"""

def fact_checker(persona,persona_message):
    completion =chat_completion(fact_checker_prompt.format(persona=persona,persona_message=persona_message), user="give us the questions generated, answers and overall score")
    return completion.choices[0].message["content"]

if fallback_contact:
    if "messages" not in st.session_state:
        st.session_state.messages = []
        persona_message = f"Hi, this is {name}, I am the {persona} at {organization}, hope you are doing well, wanted to talk to you for a minute, is it a good time?"
        st.session_state.messages.append({"role": "assistant", "content": persona_dialogue(persona_message, persona=persona)})

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def chat(prompt):
    conversation_ended = False
    st.session_state.messages.append({"role": "user", "content": customer_dialogue(prompt)})
    conversation = [message["content"] for message in st.session_state.messages]
    if use_generation==True:
        vdb_response_1=knowledge_base.invoke(prompt)
        print(vdb_response_1)
        update_chat_history(prompt,str(vdb_response_1))
        assistant_input=conversation_analyser(objective, "\n".join(conversation), persona)
        if "I don't know" in str(vdb_response_1) :
            print("####",assistant_input)
            persona_resp = persona_response_without_organization(assistant_input, "\n".join(conversation), persona, name, organization,task, objective, fallback_contact,big_five_traits)
        else: 
            print("###", assistant_input)
            persona_resp=persona_response_with_organization(assistant_input, "\n".join(conversation), persona, name, organization,task, objective, fallback_contact,big_five_traits,str(vdb_response_1))
        #print("original_response", persona_resp)
    else:
        vdb_response_1=knowledge_base.similarity_search_with_relevance_scores(prompt)
        if vdb_response_1:
            first_result = vdb_response_1[0]
            content, relevance_score = first_result
            update_chat_history(prompt,str(content))
            assistant_input=conversation_analyser(objective, "\n".join(conversation), persona)
            if float(relevance_score)<0.8:
                persona_resp = persona_response_without_organization(assistant_input, "\n".join(conversation), persona, name, organization,task, objective, fallback_contact,big_five_traits)
            elif float(relevance_score)>0.8:
                persona_resp=persona_response_with_organization(assistant_input, "\n".join(conversation), persona, name, organization,task, objective, fallback_contact,big_five_traits,content)

    #update_chat_history(prompt,str(vdb_response_1))
    #assistant_input=conversation_analyser(objective, "\n".join(conversation), persona)
    #if "I don't know" in str(vdb_response_1) :
    #    persona_resp = persona_response_without_organization(assistant_input, "\n".join(conversation), persona, name, organization,task, objective, fallback_contact,big_five_traits)
    #else: 
    #    persona_resp=persona_response_with_organization(assistant_input, "\n".join(conversation), persona, name, organization,task, objective, fallback_contact,big_five_traits,vdb_response_1)
    #print("original_response", persona_resp)
    auth=authorization_check(persona_resp,persona)
    #vdb_response_1=knowledge_base.invoke(prompt)
    #response_customer=fact_check_1(conversation=conversation)
    #response_persona=fact_check_1(customer_message=persona_resp)
    #print(response_customer)
    # for fact adding/checking through VDB 
    #if "I don't know" in str(vdb_response_1) :
        #vdb_response_1=knowledge_base.invoke(response_customer)
    #    persona_resp=persona_response_with_organization(assistant_input, "\n".join(conversation), persona, name, organization,task, objective, fallback_contact,big_five_traits,vdb_response_1)
        # print("persona_resp_after_adding_company_stuff_to_prompt",persona_resp)
    data = [{
         'question': prompt,
         'context': str(vdb_response_1),
         'response': persona_resp}]
    eval_llm = EvalLLM(openai_api_key=OPENAI_API_KEY)
    results = eval_llm.evaluate(data=data,
                 checks=[Evals.CONTEXT_RELEVANCE, Evals.FACTUAL_ACCURACY, Evals.RESPONSE_RELEVANCE])
     # Extract specific scores from the JSON objects
    scores_context_relevance = [item["score_context_relevance"] for item in results]
    scores_factual_accuracy = [item["score_factual_accuracy"] for item in results]
    # #scores_response_relevance = [item["score_response_relevance"] for item in results]
    # #st.write(f"Context Relevance Customer : {scores_context_relevance}")
    # #st.write(f"Factual Accuracy Customer : {scores_factual_accuracy}")
    print("#### Context Relevance Customer", scores_context_relevance)
    print("#### Factual Accuracy Customer", scores_factual_accuracy)
        #for score in scores_factual_accuracy:
        #    if score < 0.5 :
        #        vdb_summarized_reposnse_1= summarized_vdb_response_1(message=vdb_response_1)
        #        print("vbd response", vdb_response_1)
        #        persona_resp=replace_product_company_data(persona_resp,vdb_summarized_reposnse_1)
        #        print("replaced_perosna_resp",persona_resp)
        #print("#### Response relevance Customer",scores_response_relevance)

    #if "Yes" in response_persona:
    #    vdb_response_2=knowledge_base.run(persona_resp)
    #    data = [{
    #        'question': persona_resp,
    #        'context': vdb_response_2,
    #        'response': persona_resp}]
    #    eval_llm = EvalLLM(openai_api_key=OPENAI_API_KEY)
    #    results = eval_llm.evaluate(data=data,
    #                checks=[Evals.CONTEXT_RELEVANCE, Evals.FACTUAL_ACCURACY, Evals.RESPONSE_RELEVANCE])
    #    # Extract specific scores from the JSON objects
    #    scores_context_relevance = [item["score_context_relevance"] for item in results]
    #    scores_factual_accuracy = [item["score_factual_accuracy"] for item in results]
        #scores_response_relevance = [item["score_response_relevance"] for item in results]
    #    st.write(f"Context Relevance Persona : {scores_context_relevance}")
    #   st.write(f"Factual Accuracy Persona : {scores_factual_accuracy}")
    #    print("#### Context Relevance Perosna", scores_context_relevance)
    #    print("#### Factual Accuracy Perosna", scores_factual_accuracy)
        #print("#### Response relevance Persona",scores_response_relevance)
    #    vdb_summarized_reposnse_2= summarized_vdb_response_1(message=response_persona,question=vdb_response_2)
        #print("###VBD Reponse####",vdb_summarized_reposnse_1)
    #    persona_resp=replace_product_company_data(persona_resp,vdb_summarized_reposnse_2)
        #print(vdb_summarized_reposnse_1)
        #assistant_input+="You can use this to answer about company or product"+vdb_summarized_reposnse_1
        #print("#### VDB added to assistant input ####", assistant_input)
        #persona_resp = persona_response(assistant_input, "\n".join(conversation), persona, name, organization, product, task, objective, fallback_contact,conversation_style,big_five_traits)
    #for Auth purpose 
    if auth=="Yes":
        assistant_input+="Remember You're never going to generate any message related to 'Legal, Ethical Compliances, Promotional, Personalization and Sales of company'"
        persona_resp = persona_response_with_organization(assistant_input, "\n".join(conversation), persona, name, organization, task, objective, fallback_contact,big_five_traits,vdb_response_1)
    #print(assistant_input)
    if '<END_OF_CONVERSATION>' in persona_resp and user_id :
        user_random=random.randint(10,89376559)
        csv_filename = save_conversation_to_csv(user_id + str(user_random), st.session_state.messages)
        st.write(f"Saved to CSV file: {csv_filename}")
        # Upload to Google Cloud Storage
        bucket_name = 'chat-saves'
        destination_blob_name = f'conversations/{csv_filename}'  # Modify the destination as needed
        upload_to_google_cloud_storage(bucket_name, csv_filename, destination_blob_name)
        st.write(f"Uploaded to Google Cloud Storage: {destination_blob_name}")
        persona_resp = persona_dialogue(persona_resp,persona=persona)
        conversation_ended = True
    # Add the assistant's response to the conversation
    st.session_state.messages.append({"role": "assistant", "content": persona_dialogue(persona_resp,persona=persona)})

    #print(conversation)
    # Notify if the conversation has ended
    if conversation_ended:
        st.session_state.messages.append({"role": "assistant", "content": "Conversation is ended!"})
    facts= fact_checker(persona,persona_resp)
    #print(facts)
    #print("persona_resp",persona_resp)
    return persona_resp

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
