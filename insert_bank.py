from pymongo import MongoClient
import datetime

# même configuration
client = MongoClient("mongodb://root:example@localhost:27017/")

# Création de la base de données bank
db = client.bank

# Données d'exemple pour les comptes
accounts_data = [
    {
        "account_holder": "Linus Torvalds",
        "account_id": "MDB829001337",
        "account_type": "checking",
        "balance": 50352434,
        "last_updated": datetime.datetime.utcnow(),
        "transfers_complete": []
    },
    {
        "account_holder": "Ada Lovelace",
        "account_id": "MDB011235813",
        "account_type": "checking",
        "balance": 60218,
        "last_updated": datetime.datetime.utcnow(),
        "transfers_complete": []
    },
    {
        "account_holder": "Muhammad ibn Musa al-Khwarizmi",
        "account_id": "MDBB29000001",
        "account_type": "savings",
        "balance": 267914296,
        "last_updated": datetime.datetime.utcnow(),
        "transfers_complete": []
    }
]

# Insertion des données
result = db.accounts.insert_many(accounts_data)
print(f" {len(result.inserted_ids)} comptes insérés dans la base 'bank'")

# Vérification
print("\n Ouvre MongoDB Compass pour voir les données :")
print("URI: mongodb://root:example@localhost:27017/")
print("Base de données: bank")
print("Collection: accounts")

client.close()