from pymongo import MongoClient


def get_database():
    # Provide the mongodb atlas url to connect python to mongodb using pymongo

    from pymongo.mongo_client import MongoClient
    from pymongo.server_api import ServerApi

    from pymongo.mongo_client import MongoClient
    from pymongo.server_api import ServerApi

    uri = "mongodb+srv://nimayshah1118:<db_password>@cardiosense.k9sqc.mongodb.net/?retryWrites=true&w=majority&appName=CardioSense"

    # Create a new client and connect to the server
    client = MongoClient(uri, server_api=ServerApi('1'))

    # Send a ping to confirm a successful connection
    try:
        client.admin.command('ping')
        print("Pinged your deployment. You successfully connected to MongoDB!")
    except Exception as e:
        print(e)

    # Create the database for our example (we will use the same database throughout the tutorial
    return client['CardioSense']


# This is added so that many files can reuse the function get_database()
if __name__ == "__main__":
    # Get the database
    dbname = get_database()