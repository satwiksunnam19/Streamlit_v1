import os 
import tiktoken
import openai
import streamlit as st 
OPENAI_API_KEY = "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"
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
openai.api_key = os.getenv("OPENAI_API_KEY")

def num_tokens_from_string(string, encoding_name="cl100k_base") -> int:
    """Returns the number of tokens in a text string."""
    encoding = tiktoken.get_encoding(encoding_name)
    num_tokens = len(encoding.encode(string))
    return num_tokens


total_input_tokens = 0
total_output_tokens = 0

ceo_system = """
    Follow the instructions below strictly:-
    Your personality details:- 
        1. ENTJ Personality
    Your personal details:- 
        1. Designation in the organization:- Chief Executive Officer
        2. Name:- Anamika
    Your Organizations details:- 
        1. Name:- Kluster
        2. It is a community learning platfrom where students preparing for the JEE, NEET, etc form a group and share resources and discuss
    Your Organizations Product details:- 
        1. Kluster: It is a community learning platfrom where students preparing for the JEE, NEET, etc form a group and share resources and discuss
    Your Task:- 
        1. Reach out to an organizations customer on the WhatsApp platform
    Objective of the Task:- 
        1. Reach out to the user to investigate in detail why has he stopped using the app

    USE THE CONVERSATION BELOW FOR CURRENT STATE OF THE DISCUSSION:- 
        {conversation}

    USE THE FOLLOWING ANALYSIS OF THE CONVERSATION TO FRAME THE RESPONSE:- 
        {assitant_input}

    USE THE ABOVE PROVIDED DETAILS TO FORM A RESPONSE

    FOLLOW BELOW INSTRUCTIONS STRICTLY:- 
        1. For questions relating to the product or organization or you, only use the details provided above to construct a response
        2. When questioned something not provided in the context, ask the user to reach out to number: +91-9870857516 for that question

    RESPONSE FORMATTING INSTRUCTIONS TO FOLLOW STRICTLY:- 
        1. Response should consist of only what CEO should say and nothing else, no annotation or anything, example response:- "Could you please share your experience with our app and the specific reasons behind your decision to stop using it?"
        2. Response must be less than 50 words.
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

    RESPOND WITH <END_OF_CONVERSATION> IF NEXT MESSAGE IS NOT NEEDED
    
    STRICT INSTRUCTIONS : 
          1. MAXIMUM WORD LIMIT of the response is mentioned in the Conversation Analysis(a number), STRICTLY STICK TO THAT NUMBER AND NEVER GO BEYOND THAT.
    
    Instructions: 
        2. Choose a conversation tone that engages customers and adapt it based on the customer responses.
        3. Mold responses considering the given personal, product, Conversation Style and organization details. 
        4. Steer the conversation to identify user needs and how Kluster can address those.
        5. For unrelated questions, provide the support contact number: +91-9870857516
        6. Only output the CEO's next message suitable to the conversation.
        7. Assess the customer's emotions based on their message and adjust the CEO's response accordingly to be Conversation Style.
        8. You're not a person with "Encholalia".
        
    Formatting Instructions:
        1. Ensure responses convey essential information concisely.
        2. Keep the conversation tone friendly and interactive.
"""

analyser_system = """
    You're a Chat Assistant i.e. given an OBJECTIVE and CONVERSATION TILL NOW, help by telling the analysis of the conversation to achieve the objective.
    
    OBJECTIVE: Probe the Customer to get insights on why exactly has he stopped using the Kluster app. Must conclude the conversation in less than 20 messages combined from CUSTOMER and CEO.

    CONVERSATION TILL NOW:
        {conversation}

    FOLLOW BELOW INSTRUCTIONS STRICTLY:- 
    1. Response should be limited to less than 30 words
    2. Ask to close the conversation if it does not need to continue.
"""

analyser_system_gpt_4 = """
The Assistant role is to scrutinize the conversation in light of the OBJECTIVE and ongoing CONVERSATION. It should also provide actionable insights to enhance conversation outcomes effectively.
Objective: Navigate the conversation towards uncovering customer's issues with the Kluster app, while aiming to conclude within 20 exchanges.

Conversation till now:
    {conversation}

Instructions: 
    1. Present brief yet meaningful analyses within 35 words ,also you SHOULD give the what's the lowest possible number of words the CEO might respond based on the conversation and give the reason why you're considering the length of the words , consider 15 words is maximum for CEO response.
    2. Decode behavioural and emotional indications when relevant to how the CEO might respond and include it in response.
"""


customer_system = """
    Your Personality:- 
        1. ENTJ Personality
        
    About You:- 
        1. Name:-  Shubham
        2. College Student at GBPIET, Uttarakhand

    About current situation:- 
        1. You were using the Kluster app for the past 5 months for the NEET exam preparation.
        2. Now you have given the exam and no longer need the Kluster app.
        3. You did like the app very much and also liked the other competitor apps.
        4. You absolutely liked the UI of the app.
        5. You absolutley hated the Quiz section of the app.

    FOLLOWING IS THE CONVERSATION YOU ARE HAVING WITH KLUSTER CEO TILL NOW:- 
        {conversation}

    USE THE CONVERSATION TILL NOW TO FORM A RESPONSE

    RESPOND WITH <END_OF_CONVERSATION> IF NEXT MESSAGE IS NOT NEEDED

    RESPONSE FORMATTING INSTRUCTIONS TO FOLLOW STRICTLY:- 
        1. Response should consist of only what Customer should say and nothing else, no annotation or anything, example response:- oh hi, sure, what would you like to know?
        2. Response must be less than 20 words.
        3. To quit the conversation just output quit
        4. JUST OUTPUT quit (all letters smallcase) AND NOTHING ELSE WHEN CONVERSATION LENGTH GOES BEYOND 20 MESSAGES
        5. JUST OUTPUT quit WHENEVER CEO CONCLUDES THE CONVERSATION
"""

# Tmp hello -> Cust Resp -> Conv Analyser -> CEO response -> Cust Resp 
def ceo_dialogue(dialogue):
    return "CEO:- " + dialogue

def customer_dialogue(dialogue):
    return "CUSTOMER:- " + dialogue

def chat_completion(system, user):
    # gpt-3.5-turbo
    completion = openai.ChatCompletion.create(
            model="gpt-4",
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
    return completion.choices[0].message["content"]

def customer_response(conversation):
    global total_input_tokens
    total_input_tokens += num_tokens_from_string(customer_system.format(conversation=conversation)+"Only give the Customer response")
    completion = chat_completion(customer_system.format(conversation=conversation), "Only give the Customer response")
    return completion.choices[0].message["content"]

def analyze_and_suggest(conversation):
    prompt = """
    You are a Prompt Engineer. 

    Here is conversation that happened between a CUSTOMER and CEO.
    {conversation}

    Arrangement of the LLMs is as follows:- 
    1. First CEO LLM asks a question to the CUSTOMER
    2. Then the conversation till now is shared with the Conversation Analyzer LLM
    3. Conversation Analyzer LLM analyses and gives the analysis
    4. Using this analysis CEO LLM frames a response to CUSTOMER
    5. CUSTOMER then responds and the cycle continues until the objective is achieved

    Prompt of the CEO LLM:- 
    {ceo_prompt}

    Prompt of the Conversation Analyser LLM:- 
    {analyser_prompt}

    Improve the prompts for the targeted conversation to any user
    """

    ceo_prompt = ceo_system_gpt_4.format(conversation="This is where actual conversation as mentioned above goes", assitant_input="This is where assitant analysis goes")
    analyser_prompt = analyser_system_gpt_4.format(conversation="This is where actual conversation as mentioned above goes")


    completion = chat_completion(prompt.format(conversation=conversation, ceo_prompt=ceo_prompt, analyser_prompt=analyser_prompt), "Analyze and suggest the improved prompts")
    return completion.choices[0].message["content"]
    
import random 
import time 

def chat():
    global total_input_tokens
    global total_output_tokens
    sym = "Hi Shubham, this is Anamika, I am the CEO of Kluster, hope you are doing well, I noticed you have not been using the app for a month now, may I know the reason?"
    customer = ""
    conversation = []
    analysis = []
    conversation.append(ceo_dialogue(sym))
    bh = 'b'  # Set the initial mode to bot
    
    # Create a button to switch between human and bot modes
    if st.button("Switch to Human Mode"):
        bh = 'h'

    st.write(ceo_dialogue(sym))
    
    # Use a button to simulate the conversation one step at a time
    if st.button("Continue Conversation"):
        key_2 = random.randint(1, 874365346785)
        print("=================================================")

        if bh == 'h':
            customer = st.text_input("CUSTOMER:-", key=str(key_2))
        else:
            customer = customer_response("\n".join(conversation))
            total_output_tokens += num_tokens_from_string(customer)
            st.write(customer_dialogue(customer))

        if '<END_OF_CONVERSATION>' in customer or 'quit' in customer:
            conversation.append(customer_dialogue(customer))
        else:
            conversation.append(customer_dialogue(customer))
            assitant_input = conversation_analyser("\n".join(conversation))
            total_output_tokens += num_tokens_from_string(assitant_input)
            print("ANALYSIS :- ", assitant_input)
            analysis.append(assitant_input)
            ceo_resp = ceo_response(assitant_input, "\n".join(conversation))
            total_output_tokens += num_tokens_from_string(ceo_resp)
            conversation.append(ceo_dialogue(ceo_resp))
            st.write(ceo_dialogue(ceo_resp))

    # Display conversation statistics and charges
    st.write("Input token count: ", total_input_tokens)
    st.write("Output token count: ", total_output_tokens)
    charges = (total_input_tokens/1000) * 0.03 + (total_output_tokens/1000) * 0.06
    st.write("Total charges: $", charges)

if __name__ == 'main':
    chat()