from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from models.order import Order
from repositories.order_repository import OrderRepository
from repositories.product_repository import ProductRepository
from repositories.user_repository import UserRepository
from schemas.order import OrderCreate, OrderUpdate


class OrderService:
    def __init__(
        self,
        repository: OrderRepository,
        user_repository: UserRepository,
        product_repository: ProductRepository,
    ):
        self.repository = repository
        self.user_repository = user_repository
        self.product_repository = product_repository

    async def get_orders(self, limit: int, offset: int) -> list[Order]:
        return await self.repository.get_all(limit, offset)

    async def get_order(self, order_id: int) -> Order:
        order = await self.repository.get_by_id(order_id)
        if order is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "შეკვეთა ვერ მოიძებნა")
        return order

    async def create_order(self, data: OrderCreate) -> Order:
        user = await self.user_repository.get_by_id(data.user_id)
        if user is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "მომხმარებელი ვერ მოიძებნა")
        product = await self.product_repository.get_by_id(data.product_id)
        if product is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "პროდუქტი ვერ მოიძებნა")
        self._check_stock(product.stock, data.quantity)
        return await self.repository.create(data.model_dump())

    async def update_order(self, order_id: int, data: OrderUpdate) -> Order:
        order = await self.get_order(order_id)
        if data.quantity is not None:
            product = await self.product_repository.get_by_id(order.product_id)
            self._check_stock(product.stock, data.quantity)
        return await self.repository.update(order, data.model_dump(exclude_none=True))

    async def delete_order(self, order_id: int) -> None:
        order = await self.get_order(order_id)
        await self.repository.delete(order)

    @staticmethod
    def _check_stock(stock: int, quantity: int) -> None:
        if quantity > stock:
            raise HTTPException(status.HTTP_409_CONFLICT, "მარაგი საკმარისი არ არის")


async def get_order_service(db: AsyncSession = Depends(get_db)) -> OrderService:
    return OrderService(
        OrderRepository(db),
        UserRepository(db),
        ProductRepository(db),
    )
