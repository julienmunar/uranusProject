from typing import List, Optional

from _infrastructure.database.dbSync import get_database

from .model import DrawingModel


class DrawingController:
    def __init__(self):
        self.db = get_database()
        self.collection_name = "drawings"

    async def create_drawing(self, drawing: DrawingModel) -> str:
        """Crée un nouveau tirage en base de données"""
        collection = self.db[self.collection_name]
        drawing_dict = drawing.model_dump()
        result = await collection.insert_one(drawing_dict)
        return str(result.inserted_id)

    async def create_or_update_drawing(self, drawing: DrawingModel) -> Optional[str]:
        """Crée ou met à jour un tirage basé sur l'identifiant unique"""
        collection = self.db[self.collection_name]
        drawing_dict = drawing.model_dump()
        unique_id = drawing.get_unique_id()
        
        # Construire la requête de recherche
        if drawing.sequence:
            query = {"sequence": drawing.sequence}
        else:
            # Pour les anciens tirages sans sequence, utiliser uniquement la date
            query = {"date": drawing.date}
        
        # Vérifier si le tirage existe déjà
        existing = await collection.find_one(query)
        
        if existing:
            # Mettre à jour
            drawing_dict["updated_at"] = drawing.updated_at
            await collection.update_one(query, {"$set": drawing_dict})
            return str(existing.get("_id"))
        else:
            # Créer
            result = await collection.insert_one(drawing_dict)
            return str(result.inserted_id)

    async def create_or_update_many(self, drawings: List[DrawingModel]) -> dict:
        """Crée ou met à jour plusieurs tirages"""
        created = 0
        updated = 0
        
        for drawing in drawings:
            collection = self.db[self.collection_name]
            drawing_dict = drawing.model_dump()
            
            # Ajouter l'identifiant unique pour faciliter les recherches futures
            unique_id = drawing.get_unique_id()
            drawing_dict["unique_id"] = unique_id
            
            # Construire la requête de recherche selon si sequence existe ou non
            if drawing.sequence:
                query = {"sequence": drawing.sequence}
            else:
                # Pour les anciens tirages sans sequence, utiliser uniquement la date
                query = {"date": drawing.date}
            
            existing = await collection.find_one(query)
            
            if existing:
                drawing_dict["updated_at"] = drawing.updated_at
                await collection.update_one(query, {"$set": drawing_dict})
                updated += 1
            else:
                await collection.insert_one(drawing_dict)
                created += 1
        
        return {"created": created, "updated": updated}

    async def get_all_drawings(self) -> List[dict]:
        """Récupère tous les tirages"""
        collection = self.db[self.collection_name]
        cursor = collection.find({})
        drawings = await cursor.to_list(length=None)
        return drawings

    async def get_drawing_by_sequence(self, sequence: str) -> Optional[dict]:
        """Récupère un tirage par sa séquence"""
        collection = self.db[self.collection_name]
        return await collection.find_one({"sequence": sequence})