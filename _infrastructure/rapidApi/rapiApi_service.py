import os
from typing import List

import httpx

from contexts.drawing.model import DrawingModel


class RapiApiService:
    def __init__(self):
        self.api_key = os.getenv("RAPID_API_KEY")
        self.api_host = os.getenv("RAPID_API_HOST", "euro-millions.p.rapidapi.com")
        self.base_url = f"https://{self.api_host}"

    async def get_all_results(self) -> List[dict]:
        """Récupère tous les résultats de l'EuroMillions depuis l'API RapidAPI"""
        if not self.api_key:
            raise ValueError("RAPID_API_KEY n'est pas définie dans les variables d'environnement")
        
        url = f"{self.base_url}/results/history/allresults"
        headers = {
            "X-RapidAPI-Key": self.api_key,
            "X-RapidAPI-Host": self.api_host
        }
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()