from pymongo import MongoClient
import datetime
from bson import ObjectId

# Configuration de connexion
client = MongoClient("mongodb://root:example@localhost:27017/")
db = client.bank
accounts_collection = db.accounts

def insert_operations():
    print("=== OPÉRATIONS D'INSERTION ===")
    
    # Insertion d'un seul document
    new_account = {
        "account_holder": "Marie Curie",
        "account_id": "MDB123456789",
        "account_type": "savings",
        "balance": 150000,
        "last_updated": datetime.datetime.now(datetime.UTC),
        "transfers_complete": []
    }
    
    result = accounts_collection.insert_one(new_account)
    print(f" Document inséré avec l'ID: {result.inserted_id}")
    
    # Insertion de plusieurs documents
    new_accounts = [
        {
            "account_holder": "Albert Einstein",
            "account_id": "MDB987654321",
            "account_type": "checking",
            "balance": 75000,
            "last_updated": datetime.datetime.now(datetime.UTC),
            "transfers_complete": []
        },
        {
            "account_holder": "Alan Turing",
            "account_id": "MDB555555555",
            "account_type": "savings",
            "balance": 200000,
            "last_updated": datetime.datetime.now(datetime.UTC),
            "transfers_complete": []
        }
    ]
    
    result = accounts_collection.insert_many(new_accounts)
    print(f" {len(result.inserted_ids)} documents insérés")

def find_operations():
    print("\n=== OPÉRATIONS DE RECHERCHE ===")
    
    # Recherche des comptes avec un solde > 4700
    print("1. Comptes avec solde > 4700:")
    documents_to_find = {"balance": {"$gt": 4700}}
    cursor = accounts_collection.find(documents_to_find)
    
    count_high_balance = 0
    for document in cursor:
        print(f"   - {document['account_holder']}: {document['balance']}€")
        count_high_balance += 1
    print(f"   Total: {count_high_balance} comptes")
    
    # Recherche des comptes d'épargne
    print("\n2. Comptes d'épargne:")
    savings_accounts = accounts_collection.find({"account_type": "savings"})
    
    count_savings = 0
    for account in savings_accounts:
        print(f"   - {account['account_holder']}: {account['balance']}€")
        count_savings += 1
    print(f"   Total: {count_savings} comptes d'épargne")
    
    # Compter tous les documents
    total_accounts = accounts_collection.count_documents({})
    print(f"\n3. Total des comptes dans la collection: {total_accounts}")

def update_operations():
    print("\n=== OPÉRATIONS DE MISE À JOUR ===")
    
    # Ajouter 200€ à tous les comptes
    result = accounts_collection.update_many(
        {},  # Filtre vide = tous les documents
        {"$inc": {"balance": 200}}
    )
    print(f"1. {result.modified_count} comptes mis à jour (+200€)")
    
    # Ajouter un numéro de transfert aux comptes chèques
    select_accounts = {"account_type": "checking"}
    add_transfer = {"$push": {"transfers_complete": "TR4133080000"}}
    
    result = accounts_collection.update_many(select_accounts, add_transfer)
    print(f"2. {result.modified_count} comptes chèques mis à jour avec le transfert")

def delete_operations():
    print("\n=== OPÉRATIONS DE SUPPRESSION ===")
    
    # D'abord, créons un compte avec un solde bas pour tester la suppression
    test_low_balance_account = {
        "account_holder": "Test Low Balance",
        "account_id": "MDB000000001",
        "account_type": "checking",
        "balance": 100,  # Solde bas pour test
        "last_updated": datetime.datetime.now(datetime.UTC),
        "transfers_complete": []
    }
    
    accounts_collection.insert_one(test_low_balance_account)
    print(" Compte test avec solde bas inséré pour la démo de suppression")
    
    # Supprimer les comptes avec solde < 500
    documents_to_delete = {"balance": {"$lt": 500}}
    result = accounts_collection.delete_many(documents_to_delete)
    print(f" {result.deleted_count} comptes supprimés (solde < 500)")

if __name__ == "__main__":
    print(" DÉBUT DES OPÉRATIONS CRUD SUR MONGODB")
    print("=" * 50)
    
    insert_operations()
    find_operations() 
    update_operations()
    delete_operations()
    
    client.close()
    print("\n TOUTES LES OPÉRATIONS CRUD SONT TERMINÉES!")