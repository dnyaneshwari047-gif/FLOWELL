
from pymongo import MongoClient, ASCENDING
from config import Config

# Connect to MongoDB
client = MongoClient(
    Config.MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Select FloWell database
db = client[Config.DB_NAME]


# Test MongoDB connection
def test_connection():
    client.admin.command("ping")
    return True


# Create database indexes
def create_indexes():
    db.users.create_index(
        [("email", ASCENDING)],
        unique=True
    )

    db.cycles.create_index(
        [("user_id", ASCENDING), ("start_date", ASCENDING)]
    )

    db.symptoms.create_index(
        [("user_id", ASCENDING), ("date", ASCENDING)]
    )

    db.moods.create_index(
        [("user_id", ASCENDING), ("date", ASCENDING)]
    )

    db.journals.create_index(
        [("user_id", ASCENDING), ("date", ASCENDING)]
    )

    db.reminders.create_index(
        [("user_id", ASCENDING), ("reminder_date", ASCENDING)]
    )
