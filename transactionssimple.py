from pymongo import MongoClient
import datetime

# Configuration de connexion
client = MongoClient("mongodb://root:example@localhost:27017/")

def safe_transfer(
    transfer_id=None,
    account_id_receiver=None,
    account_id_sender=None,
    transfer_amount=None
):
    """
    Simulation sécurisée d'une transaction sans replica set
    """
    print(f" Début du transfert: {transfer_id}")
    print(f"   De: {account_id_sender}")
    print(f"   Vers: {account_id_receiver}") 
    print(f"   Montant: {transfer_amount}€")
    
    # Définition des collections
    accounts_collection = client.bank.accounts
    transfers_collection = client.bank.transfers
    
    try:
        # Vérification que les comptes existent
        sender_account = accounts_collection.find_one({"account_id": account_id_sender})
        receiver_account = accounts_collection.find_one({"account_id": account_id_receiver})
        
        if not sender_account:
            raise Exception(f" Compte envoyeur {account_id_sender} non trouvé")
        if not receiver_account:
            raise Exception(f" Compte receveur {account_id_receiver} non trouvé")
        
        # Vérification du solde suffisant
        if sender_account["balance"] < transfer_amount:
            raise Exception(f" Solde insuffisant pour {account_id_sender}")
        
        print(" Vérifications passées: comptes existent et solde suffisant")
        
        # Création du document de transfert
        transfer = {
            "transfer_id": transfer_id,
            "to_account": account_id_receiver,
            "from_account": account_id_sender,
            "amount": transfer_amount,
            "date": datetime.datetime.now(datetime.UTC),
            "status": "completed"
        }
        
        # OPÉRATION 1: Débiter le compte envoyeur
        result_sender = accounts_collection.update_one(
            {"account_id": account_id_sender},
            {
                "$inc": {"balance": -transfer_amount},
                "$push": {"transfers_complete": transfer_id}
            }
        )
        
        if result_sender.modified_count == 0:
            raise Exception(f" Échec du débit du compte {account_id_sender}")
        
        print(f"    Compte {account_id_sender} débité de {transfer_amount}€")
        
        # OPÉRATION 2: Créditer le compte receveur
        result_receiver = accounts_collection.update_one(
            {"account_id": account_id_receiver},
            {
                "$inc": {"balance": transfer_amount},
                "$push": {"transfers_complete": transfer_id}
            }
        )
        
        if result_receiver.modified_count == 0:
            # Compensation en cas d'échec du crédit
            accounts_collection.update_one(
                {"account_id": account_id_sender},
                {"$inc": {"balance": transfer_amount}}
            )
            raise Exception(f" Échec du crédit du compte {account_id_receiver} - Transaction annulée")
        
        print(f"    Compte {account_id_receiver} crédité de {transfer_amount}€")
        
        # OPÉRATION 3: Enregistrer le transfert
        transfers_collection.insert_one(transfer)
        print(f"    Transfert {transfer_id} enregistré")
        
        print(" Transfert réussi!")
        return True
        
    except Exception as e:
        print(f" Erreur lors du transfert: {e}")
        return False

def execute_transfer_1():
    """
    Premier transfert: Marie Curie → Albert Einstein
    """
    print("\n" + "="*60)
    print(" TRANSFERT 1: Marie Curie → Albert Einstein")
    print("="*60)
    
    success = safe_transfer(
        transfer_id="TR218721873",
        account_id_receiver="MDB987654321",  # Albert Einstein
        account_id_sender="MDB123456789",    # Marie Curie  
        transfer_amount=5000
    )
    
    if success:
        print(" Transfert 1 complété avec succès!")
    else:
        print(" Transfert 1 a échoué!")

def execute_transfer_2():
    """
    Deuxième transfert: Alan Turing → Linus Torvalds
    """
    print("\n" + "="*60)
    print(" TRANSFERT 2: Alan Turing → Linus Torvalds")
    print("="*60)
    
    success = safe_transfer(
        transfer_id="TR999888777",
        account_id_receiver="MDB829001337",  # Linus Torvalds
        account_id_sender="MDB555555555",    # Alan Turing
        transfer_amount=10000
    )
    
    if success:
        print(" Transfert 2 complété avec succès!")
    else:
        print(" Transfert 2 a échoué!")

def check_balances():
    """
    Vérifie les soldes avant et après les transferts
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
            transfers_count = len(account.get("transfers_complete", []))
            print(f"   {account['account_holder']}: {account['balance']}€ (transferts: {transfers_count})")
        else:
            print(f"    Compte {account_id} non trouvé")

def show_transfers():
    """
    Affiche l'historique des transferts
    """
    print("\n" + "="*60)
    print(" HISTORIQUE DES TRANSFERTS")
    print("="*60)
    
    transfers_collection = client.bank.transfers
    transfers = transfers_collection.find().sort("date", -1)
    
    transfer_count = 0
    for transfer in transfers:
        print(f"   {transfer['transfer_id']}: {transfer['from_account']} → {transfer['to_account']} - {transfer['amount']}€")
        transfer_count += 1
    
    if transfer_count == 0:
        print("   Aucun transfert enregistré")

if __name__ == "__main__":
    print(" DÉBUT DES TRANSFERTS MONGODB (Version Simplifiée)")
    
    # Vérification des soldes avant
    check_balances()
    
    # Exécution des transferts
    execute_transfer_1()
    execute_transfer_2()
    
    # Vérification des soldes après
    check_balances()
    
    # Affichage de l'historique
    show_transfers()
    
    client.close()
    print("\n TOUS LES TRANSFERTS SONT TERMINÉS!")