import os
import ssl
from typing import Optional

import certifi
from pymongo import AsyncMongoClient
from pymongo.errors import ConnectionFailure


class Database:
    client: Optional[AsyncMongoClient] = None
    database = None


db = Database()


async def connect_to_mongo():
    """Créer une connexion à MongoDB avec AsyncMongoClient"""
    # Priorité à MONGODB_URL si elle existe

    DB_NAME = os.getenv("DB_NAME", "uranus_db")
    
   
    host = os.getenv("DB_HOST", "localhost")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
        
   
    mongodb_url = f"mongodb+srv://{DB_USER}:{DB_PASSWORD}@{host}/{DB_NAME}?retryWrites=true&w=majority"

    
    try:

        client_options = {
            "serverSelectionTimeoutMS": 10000,
            "tls": True,
            "tlsCAFile": certifi.where(),
        }
        
        db.client = AsyncMongoClient(mongodb_url, **client_options)
        # Test de connexion
        await db.client.admin.command('ping')
        db.database = db.client[DB_NAME]
        print(f"✅ Connecté à MongoDB: {DB_NAME}")
        return db.database
    except Exception as e:
        print(f"❌ Erreur de connexion à MongoDB: {e}")
        # Masquer le mot de passe dans l'URL affichée
        safe_url = mongodb_url.split("@")[-1] if "@" in mongodb_url else mongodb_url
        print(f"   URL utilisée: mongodb://...@{safe_url}")
        print(f"   Vérifiez que MongoDB est accessible et que les identifiants sont corrects")
        raise


async def close_mongo_connection():
    """Fermer la connexion à MongoDB"""
    if db.client:
        await db.client.close()
        print("🔌 Connexion MongoDB fermée")


def get_database():
    """Obtenir l'instance de la base de données"""
    return db.database
