from fastapi import APIRouter, Depends, Query, status

from schemas.order import OrderCreate, OrderResponse, OrderUpdate
from services.order_service import OrderService, get_order_service

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    data: OrderCreate, service: OrderService = Depends(get_order_service)
):
    return await service.create_order(data)


@router.get("", response_model=list[OrderResponse])
async def get_orders(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    service: OrderService = Depends(get_order_service),
):
    return await service.get_orders(limit, offset)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(order_id: int, service: OrderService = Depends(get_order_service)):
    return await service.get_order(order_id)


@router.patch("/{order_id}", response_model=OrderResponse)
async def update_order(
    order_id: int, data: OrderUpdate, service: OrderService = Depends(get_order_service)
):
    return await service.update_order(order_id, data)


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(order_id: int, service: OrderService = Depends(get_order_service)):
    await service.delete_order(order_id)
