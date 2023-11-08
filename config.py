# Create a shared configuration file (config.py) to store the organization variable

organization = None  # Initialize to None
chat_history={}
def set_organization(org):
    global organization
    organization = org

def get_organization():
    return organization
