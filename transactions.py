from pymongo import MongoClient
import datetime

# Configuration de connexion
client = MongoClient("mongodb://root:example@localhost:27017/")

def transfer_callback(
    session, 
    transfer_id=None,
    account_id_receiver=None,
    account_id_sender=None,
    transfer_amount=None
):
    """
    Callback pour exécuter une transaction de transfert d'argent
    """
    # Définition des collections
    accounts_collection = session.client.bank.accounts
    transfers_collection = session.client.bank.transfers
    
    # Création du document de transfert
    transfer = {
        "transfer_id": transfer_id,
        "to_account": account_id_receiver,
        "from_account": account_id_sender,
        "amount": transfer_amount,
        "date": datetime.datetime.now(datetime.UTC),
        "status": "completed"
    }
    
    print(f" Début de la transaction: {transfer_id}")
    print(f"   De: {account_id_sender}")
    print(f"   Vers: {account_id_receiver}") 
    print(f"   Montant: {transfer_amount}€")
    
    # Vérification que les comptes existent
    sender_account = accounts_collection.find_one({"account_id": account_id_sender}, session=session)
    receiver_account = accounts_collection.find_one({"account_id": account_id_receiver}, session=session)
    
    if not sender_account:
        raise Exception(f" Compte envoyeur {account_id_sender} non trouvé")
    if not receiver_account:
        raise Exception(f" Compte receveur {account_id_receiver} non trouvé")
    
    # Vérification du solde suffisant
    if sender_account["balance"] < transfer_amount:
        raise Exception(f" Solde insuffisant pour {account_id_sender}")
    
    print(" Vérifications passées: comptes existent et solde suffisant")
    
    # OPÉRATION 1: Débiter le compte envoyeur
    result_sender = accounts_collection.update_one(
        {"account_id": account_id_sender},
        {
            "$inc": {"balance": -transfer_amount},
            "$push": {"transfers_complete": transfer_id}
        },
        session=session
    )
    print(f" Compte {account_id_sender} débité de {transfer_amount}€")
    
    # OPÉRATION 2: Créditer le compte receveur
    result_receiver = accounts_collection.update_one(
        {"account_id": account_id_receiver},
        {
            "$inc": {"balance": transfer_amount},
            "$push": {"transfers_complete": transfer_id}
        },
        session=session
    )
    print(f" Compte {account_id_receiver} crédité de {transfer_amount}€")
    
    # OPÉRATION 3: Enregistrer le transfert
    transfers_collection.insert_one(transfer, session=session)
    print(f" Transfert {transfer_id} enregistré")
    
    print(" Transaction réussie!")

def execute_transaction_1():
    """
    Première transaction: Marie Curie → Albert Einstein
    """
    print("\n" + "="*60)
    print(" TRANSACTION 1: Marie Curie → Albert Einstein")
    print("="*60)
    
    def callback_wrapper(s):
        transfer_callback(
            s,
            transfer_id="TR218721873",
            account_id_receiver="MDB987654321",  # Albert Einstein
            account_id_sender="MDB123456789",    # Marie Curie  
            transfer_amount=5000
        )
    
    # Exécution de la transaction
    try:
        with client.start_session() as session:
            session.with_transaction(callback_wrapper)
        print(" Transaction 1 complétée avec succès!")
        
    except Exception as e:
        print(f" Erreur lors de la transaction 1: {e}")

def execute_transaction_2():
    """
    Deuxième transaction: Alan Turing → Linus Torvalds
    """
    print("\n" + "="*60)
    print(" TRANSACTION 2: Alan Turing → Linus Torvalds")
    print("="*60)
    
    def callback_wrapper(s):
        transfer_callback(
            s,
            transfer_id="TR999888777",
            account_id_receiver="MDB829001337",  # Linus Torvalds
            account_id_sender="MDB555555555",    # Alan Turing
            transfer_amount=10000
        )
    
    # Exécution de la transaction
    try:
        with client.start_session() as session:
            session.with_transaction(callback_wrapper)
        print(" Transaction 2 complétée avec succès!")
        
    except Exception as e:
        print(f" Erreur lors de la transaction 2: {e}")

def check_balances():
    """
    Vérifie les soldes avant et après les transactions
    """
    print("\n" + "="*60)
    print(" VÉRIFICATION DES SOLDES")
    print("="*60)
    
    accounts_collection = client.bank.accounts
    
    # Comptes à vérifier
    accounts_to_check = [
        "MDB123456789",  # Marie Curie
        "MDB987654321",  # Albert Einstein  
        "MDB555555555",  # Alan Turing
        "MDB829001337"   # Linus Torvalds
    ]
    
    for account_id in accounts_to_check:
        account = accounts_collection.find_one({"account_id": account_id})
        if account:
            print(f"   {account['account_holder']}: {account['balance']}€")
        else:
            print(f"  Compte {account_id} non trouvé")

if __name__ == "__main__":
    print(" DÉBUT DES TRANSACTIONS MONGODB")
    
    # Vérification des soldes avant
    check_balances()
    
    # Exécution des transactions
    execute_transaction_1()
    execute_transaction_2()
    
    # Vérification des soldes après
    check_balances()
    
    client.close()
    print("\n TOUTES LES TRANSACTIONS SONT TERMINÉES!")