from pydantic import BaseModel, Field, model_validator

class ReviewRequest(BaseModel):
    status: str = Field(pattern="^(reviewed|dismissed|confirmed)$")

class CampaignInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    expected_return: float = Field(ge=0)
    cost_per_unit: float = Field(gt=0)

class OptimizeRequest(BaseModel):
    budget: float = Field(gt=0)
    campaigns: list[CampaignInput] = Field(min_length=1)

class IncrementalityRequest(BaseModel):
    treatment_size: int = Field(gt=0)
    treatment_conversions: int = Field(ge=0)
    control_size: int = Field(gt=0)
    control_conversions: int = Field(ge=0)
    spend: float = Field(ge=0)
    value_per_conversion: float = Field(ge=0)
    randomized: bool = False

    @model_validator(mode="after")
    def conversions_within_sample(self):
        if self.treatment_conversions > self.treatment_size or self.control_conversions > self.control_size:
            raise ValueError("Conversions cannot exceed group sample size")
        return self
