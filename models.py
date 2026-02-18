from pydantic import BaseModel, Field
from typing import Optional

class ProductSchema(BaseModel):
    name: str = Field(description="The name of the product")
    sku: str = Field(description="The stock keeping unit or unique code of the product")
    price: str = Field(description="The price of the product")
    description: Optional[str] = Field(description="A short description of the product")

class ProductCreate(ProductSchema):
    pass

class ProductResponse(ProductSchema):
    id: int

    class Config:
        from_attributes = True
