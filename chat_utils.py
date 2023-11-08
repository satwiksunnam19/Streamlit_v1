from config import chat_history

def update_chat_history(question, response):
    chat_history[question] = response
    #print("update_ch",chat_history)

def retrieve_chat_history():
   # print("retreive_ch",chat_history)
    return chat_history

