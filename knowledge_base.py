__import__('pysqlite3')
import sys
sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.prompts import PromptTemplate
from langchain.chat_models import ChatOpenAI
from langchain.schema.runnable import RunnablePassthrough
from langchain.document_loaders import TextLoader
from chat_utils import retrieve_chat_history
import os 
from gcloud import storage
import tempfile
from io import StringIO
from config import get_organization
from oauth2client.service_account import ServiceAccountCredentials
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

OPENAI_API_KEY = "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"
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY


llm = ChatOpenAI(model_name="gpt-4-1106-preview", temperature=0)

template = """Use the following pieces of context to answer the question at the end. 
If you don't know the answer, just say that "I don't know", don't try to make up an answer. 
Use three sentences maximum and keep the answer as concise as possible. 
{context}
Question: {question}
Helpful Answer:"""

rag_prompt_custom = PromptTemplate.from_template(template)

def setup_knowledge_base_with_generation(gcs_bucket_name: str, gcs_file_path: str):
    print("#####using Generation#####")
    # Initialize the GCS client
    storage_client = storage.Client(credentials=credentials, project='round-logic-390012') 

    # Get a reference to the GCS bucket
    bucket = storage_client.bucket(gcs_bucket_name)

    # Get a blob (file) from the bucket
    blob = bucket.blob(gcs_file_path)

    # Download the content of the GCS file
    product_catalog = blob.download_as_string()
    product_catalog= product_catalog.decode("utf-8")
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as temp_file:
        temp_file.write(product_catalog)
    temp_file_path = temp_file.name
    loader = TextLoader(temp_file_path)
    data = loader.load()
    #text_splitter = CharacterTextSplitter(chunk_size=400, chunk_overlap=0)
    #texts = text_splitter.split_text(product_catalog)
    text_splitter = RecursiveCharacterTextSplitter()
    all_splits = text_splitter.split_documents(data)
    vectorstore = Chroma.from_documents(documents=all_splits, embedding=OpenAIEmbeddings(model="text-embedding-ada-002"),collection_metadata={"hnsw:space": "cosine"})
    #print(retrieve_chat_history())

    rag_chain = (
        {"context":vectorstore.as_retriever(search_type="mmr", search_kwargs={'k': 4, 'lambda_mult': 0.25}), "question": RunnablePassthrough()} | rag_prompt_custom | llm
        )
    return rag_chain
    #print(texts)
    #llm = OpenAI(temperature=0)
    #embeddings = OpenAIEmbeddings(model="text-embedding-ada-002")
    #docsearch = Chroma.from_texts(
    #    texts, embeddings, collection_name="product-knowledge-base"
    #)
    #print(texts)
    #knowledge_base = RetrievalQA.from_chain_type(
    #    llm=llm, chain_type="stuff", retriever=docsearch.as_retriever()
    #)
    #return knowledge_base

# Continuously check for updates

def setup_knowledge_base_no_generation(gcs_bucket_name: str, gcs_file_path: str):
    print("####using no_generation######")
    # Initialize the GCS client
    storage_client = storage.Client(credentials=credentials, project='round-logic-390012') 

    # Get a reference to the GCS bucket
    bucket = storage_client.bucket(gcs_bucket_name)

    # Get a blob (file) from the bucket
    blob = bucket.blob(gcs_file_path)

    # Download the content of the GCS file
    product_catalog = blob.download_as_string()
    product_catalog= product_catalog.decode("utf-8")
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as temp_file:
        temp_file.write(product_catalog)
    temp_file_path = temp_file.name
    loader = TextLoader(temp_file_path)
    data = loader.load()
    #text_splitter = CharacterTextSplitter(chunk_size=400, chunk_overlap=0)
    #texts = text_splitter.split_text(product_catalog)
    text_splitter = RecursiveCharacterTextSplitter()
    all_splits = text_splitter.split_documents(data)
    vectorstore = Chroma.from_documents(documents=all_splits, embedding=OpenAIEmbeddings(model="text-embedding-ada-002"),collection_metadata={"hnsw:space": "cosine"})
    return vectorstore

organization = get_organization()

print("organization",organization)

def setup_knowledge_base(gcs_bucket_name: str, gcs_file_path:str, use_generation=True):
    if use_generation:
        return setup_knowledge_base_with_generation(gcs_bucket_name, gcs_file_path)
    else:
        return setup_knowledge_base_no_generation(gcs_bucket_name, gcs_file_path)

gcs_bucket_name = 'chat-saves'
gcs_file_path = f'conversations/{organization}.txt'
use_generation = True
knowledge_base = setup_knowledge_base(gcs_bucket_name, gcs_file_path, use_generation)
