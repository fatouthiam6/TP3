from pymongo import MongoClient

# La configuration pour MongoDB
MONGODB_URL = "mongodb://root:example@localhost:27017/"

try:
    client = MongoClient(MONGODB_URL)
    
    # Vérification de la connexion
    db_list = client.list_database_names()
    print(" Connexion réussie à MongoDB Docker")
    print("Bases de données disponibles:", db_list)
    
    client.close()
    
except Exception as e:
    print(f" Erreur de connexion: {e}")