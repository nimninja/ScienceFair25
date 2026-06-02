# Get the database using the method we defined in pymongo_test_insert file
from pymongo_get_database import get_database
dbname = get_database()
print(dbname)
collection_name = dbname["Patient_Data"]
print(collection_name)

