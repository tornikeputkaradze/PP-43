from pydantic import BaseModel, ConfigDict, Field


class OrderCreate(BaseModel):
    user_id: int
    product_id: int
    quantity: int = Field(default=1, ge=1)


class OrderUpdate(BaseModel):
    quantity: int | None = Field(default=None, ge=1)


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    product_id: int
    quantity: int
