import pymongo
from config import DB_URL, DB_NAME

# Initialize MongoDB client
dbclient = pymongo.MongoClient(DB_URL)
database = dbclient[DB_NAME]
user_data = database['users']


# Check if user is already in database
async def present_user(user_id: int):
    found = user_data.find_one({'_id': user_id})
    return bool(found)


# Add user to database
async def add_user(user_id: int):
    if not user_data.count_documents({'_id': user_id}, limit=1):
        user_data.insert_one({'_id': user_id})
    return


# Get list of all user IDs
async def full_userbase():
    user_docs = user_data.find()
    user_ids = [doc['_id'] for doc in user_docs]
    return user_ids


# Remove user from database
async def del_user(user_id: int):
    user_data.delete_one({'_id': user_id})
    return
