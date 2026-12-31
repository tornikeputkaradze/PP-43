from fastapi import APIRouter, Depends, Query, status

from schemas.product import ProductCreate, ProductResponse, ProductUpdate
from services.product_service import ProductService, get_product_service

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(data: ProductCreate, service: ProductService = Depends(get_product_service)):
    return await service.create_product(data)


@router.get("", response_model=list[ProductResponse])
async def get_products(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: ProductService = Depends(get_product_service),
):
    return await service.get_products(limit, offset)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int, service: ProductService = Depends(get_product_service)
):
    return await service.get_product(product_id)


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(product_id: int, data: ProductUpdate, service: ProductService = Depends(get_product_service),):
    return await service.update_product(product_id, data)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int, service: ProductService = Depends(get_product_service)
):
    await service.delete_product(product_id)
