import os
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
load_dotenv()

client = InferenceClient( api_key=os.environ["HUGGINGFACEHUB_API_TOKEN"], )
result = client.feature_extraction( "Today is a sunny day and I will get some ice cream.", 
                                   model="sentence-transformers/all-mpnet-base-v2", ) 
print(result)