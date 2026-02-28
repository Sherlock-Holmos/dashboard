from pydantic import BaseModel

class PredictionRequest(BaseModel):
    values: list[float]
