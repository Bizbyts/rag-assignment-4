
import os
from dotenv import load_dotenv
from astrapy import DataAPIClient

load_dotenv()

endpoint = os.getenv("ASTRA_DB_API_ENDPOINT")
token = os.getenv("ASTRA_DB_APPLICATION_TOKEN")
collection_name = os.getenv("ASTRA_DB_COLLECTION")

client = DataAPIClient()
db = client.get_database(endpoint, token=token)

existing_collections = db.list_collection_names()

if collection_name not in existing_collections:

    db.create_collection(
        collection_name,
        definition={
            "vector": {
                "dimension": 384,
                "metric": "cosine"
            }
        }
    )

    print("Collection created successfully!")

else:
    print("Collection already exists!")

print("Available collections:", db.list_collection_names())
