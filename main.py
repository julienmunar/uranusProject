import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from _infrastructure.database.dbSync import (close_mongo_connection,
                                             connect_to_mongo)
from _infrastructure.rapidApi.rapiApi_service import RapiApiService
from contexts.drawing.controller import DrawingController
from contexts.drawing.model import DrawingModel, WinnerPrize

# Charger les variables d'environnement depuis le fichier .env
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    yield
    await close_mongo_connection()


app = FastAPI(
    title="Uranus Project",
    description="Project uranus",
    version="1.0.0",
    lifespan=lifespan
)


@app.post("/api/drawings/sync")
async def sync_drawings():
    """Synchronise tous les résultats EuroMillions depuis l'API RapidAPI"""
    try:
        # Récupérer les données depuis l'API
        rapid_api_service = RapiApiService()
        results = await rapid_api_service.get_all_results()
        
        # Convertir les résultats en modèles DrawingModel
        drawings = []
        for result in results:
            # Convertir winners_prize en liste de WinnerPrize
            winners_prize_list = []
            if "winners_prize" in result and result["winners_prize"]:
                # winners_prize peut être un dict avec des clés numériques ou une liste
                if isinstance(result["winners_prize"], dict):
                    for key, prize_data in result["winners_prize"].items():
                        if isinstance(prize_data, dict) and all(k in prize_data for k in ["win_numbers", "win_stars", "winners", "prize"]):
                            winners_prize_list.append(WinnerPrize(**prize_data))
                elif isinstance(result["winners_prize"], list):
                    for prize_data in result["winners_prize"]:
                        if isinstance(prize_data, dict):
                            winners_prize_list.append(WinnerPrize(**prize_data))
            
            drawing = DrawingModel(
                sequence=result.get("sequence") if result.get("sequence") else None,
                date=result.get("date", ""),
                weekday=result.get("weekday", ""),
                year=result.get("year", ""),
                month=result.get("month", ""),
                day=result.get("day", ""),
                numbers=result.get("numbers", []),
                stars=result.get("stars", []),
                even_numbers=result.get("even_numbers", 0),
                odd_numbers=result.get("odd_numbers", 0),
                collect=result.get("collect", ""),
                winners_prize=winners_prize_list
            )
            drawings.append(drawing)
        
        # Sauvegarder en base de données
        controller = DrawingController()
        result = await controller.create_or_update_many(drawings)
        
        return {
            "message": "Synchronisation terminée",
            "total": len(drawings),
            "created": result["created"],
            "updated": result["updated"]
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la synchronisation: {str(e)}")


@app.get("/api/drawings")
async def get_all_drawings():
    """Récupère tous les tirages en base de données"""
    try:
        controller = DrawingController()
        drawings = await controller.get_all_drawings()
        return {"count": len(drawings), "drawings": drawings}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération: {str(e)}")


@app.get("/api/drawings/{sequence}")
async def get_drawing_by_sequence(sequence: str):
    """Récupère un tirage par sa séquence"""
    try:
        controller = DrawingController()
        drawing = await controller.get_drawing_by_sequence(sequence)
        if not drawing:
            raise HTTPException(status_code=404, detail="Tirage non trouvé")
        return drawing
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération: {str(e)}")


port = os.getenv('PORT', '8000')
print("\n" + "="*60)
print(" "*15 + "🚀 URANUS PROJECT API 🚀")
print("="*60)
print(f"   📍 Server running on: http://localhost:{port}")
print(f"   📚 API Documentation: http://localhost:{port}/docs")
print("="*60 + "\n")