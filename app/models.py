from typing import Literal
from pydantic import BaseModel, Field, model_validator


class Scenario(BaseModel):
    ship: Literal['AURORA','ATLAS'] = 'AURORA'
    weather: Literal['calm','mistral','storm'] = 'mistral'
    deadline: float = Field(78,ge=20,le=120)
    max_wave: float = Field(3.5,ge=0.5,le=6)
    fuel_price: float = Field(780,ge=100,le=2000)
    co2_limit: float = Field(1500,ge=50,le=5000)
    min_stops: int = Field(2,ge=0,le=5)
    required_port: Literal['','MRS','AJA','CAG','CIV','NAP','PMO'] = ''
    fuel_weight: float = Field(0.5,ge=0,le=1)
    time_weight: float = Field(0.3,ge=0,le=1)
    comfort_weight: float = Field(0.2,ge=0,le=1)

    @model_validator(mode='after')
    def positive_weights(self):
        if self.fuel_weight+self.time_weight+self.comfort_weight <= 0:
            raise ValueError('Au moins un poids doit être positif.')
        return self
