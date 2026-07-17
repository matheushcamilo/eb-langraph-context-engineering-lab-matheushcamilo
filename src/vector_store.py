from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

class ConversationVectorStore:
    # Accept a persist directory (default to ./data/chroma_db)
    def __init__(self, persist_directory: str = os.getenv("PERSIST_DIRECTORY", "./data/chroma_db")):
        ## homework:start
        ## homework:end


    def store_conversation(self, conversation: str, timestamp: datetime):
        ## homework:start
        ## homework:end

    def search_conversation(self, query: str, k: int = 3):
        ## homework:start
        ## homework:end
