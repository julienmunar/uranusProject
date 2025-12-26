from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class WinnerPrize(BaseModel):
    """Modèle représentant un prix gagnant"""
    win_numbers: str = Field(..., description="Nombre de numéros gagnants")
    win_stars: str = Field(..., description="Nombre d'étoiles gagnantes")
    winners: str = Field(..., description="Nombre de gagnants")
    prize: str = Field(..., description="Montant du prix")


class DrawingModel(BaseModel):
    """Modèle représentant un tirage EuroMillions avec tous ses détails"""
    
    sequence: Optional[str] = Field(None, description="Séquence du tirage (ex: 102/2025)")
    date: str = Field(..., description="Date du tirage (YYYY-MM-DD)")
    weekday: str = Field(..., description="Jour de la semaine")
    year: str = Field(..., description="Année")
    month: str = Field(..., description="Mois")
    day: str = Field(..., description="Jour")
    numbers: list[int] = Field(..., description="Liste des 5 numéros tirés")
    stars: list[int] = Field(..., description="Liste des 2 étoiles tirées")
    even_numbers: int = Field(..., description="Nombre de numéros pairs")
    odd_numbers: int = Field(..., description="Nombre de numéros impairs")
    collect: str = Field(..., description="Date de collecte")
    winners_prize: list[WinnerPrize] = Field(..., description="Liste des prix gagnants")
    created_at: datetime = Field(default_factory=datetime.now, description="Date de création")
    updated_at: datetime = Field(default_factory=datetime.now, description="Date de mise à jour")

    def get_unique_id(self) -> str:
        """Génère un identifiant unique pour le tirage"""
        if self.sequence:
            return self.sequence
        # Si pas de sequence, utiliser uniquement la date
        return self.date
    
    model_config = ConfigDict(
        json_encoders={
            datetime: lambda v: v.isoformat()
        },
        str_strip_whitespace=True
    )