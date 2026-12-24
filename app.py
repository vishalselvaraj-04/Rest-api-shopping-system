from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Food Model
class Food(BaseModel):
    food_id: int
    name: str
    category: str
    restaurant: str
    price: float
    stock: int


# Order Model
class Order(BaseModel):
    order_id: int
    customer_name: str
    food_id: int
    quantity: int


# Food List
foods = [
    Food(
        food_id=101,
        name="Chicken Biriyani",
        category="Non-Veg",
        restaurant="A2B",
        price=180,
        stock=20
    ),
    Food(
        food_id=102,
        name="Veg Fried Rice",
        category="Veg",
        restaurant="Annapoorna",
        price=120,
        stock=15
    ),
    Food(
        food_id=103,
        name="Chicken Burger",
        category="Fast Food",
        restaurant="KFC",
        price=150,
        stock=25
    ),
    Food(
        food_id=104,
        name="Masala Dosa",
        category="South Indian",
        restaurant="Saravana Bhavan",
        price=80,
        stock=30
    )
]

# Order List
orders = []


# GET - View all food items
@app.get("/foods")
def get_foods():
    return foods


# GET - View food by ID
@app.get("/foods/{food_id}")
def get_food(food_id: int):

    for food in foods:
        if food.food_id == food_id:
            return food

    raise HTTPException(
        status_code=404,
        detail="Food not found"
    )


# GET - Search food
@app.get("/search")
def search_food(name: str):

    result = [
        food for food in foods
        if name.lower() in food.name.lower()
    ]

    if not result:
        raise HTTPException(
            status_code=404,
            detail="No matching food found"
        )

    return result


# POST - Add new food
@app.post("/foods")
def add_food(data: Food):

    for food in foods:
        if food.food_id == data.food_id:
            raise HTTPException(
                status_code=400,
                detail="Food ID already exists"
            )

    foods.append(data)

    return {
        "message": "Food added successfully",
        "food": data
    }


# PUT - Update food
@app.put("/foods/{food_id}")
def update_food(food_id: int, data: Food):

    for index, food in enumerate(foods):

        if food.food_id == food_id:

            if data.food_id != food_id:
                raise HTTPException(
                    status_code=400,
                    detail="Food ID cannot be changed"
                )

            foods[index] = data

            return {
                "message": "Food updated successfully",
                "food": data
            }

    raise HTTPException(
        status_code=404,
        detail="Food not found"
    )


# DELETE - Delete food
@app.delete("/foods/{food_id}")
def delete_food(food_id: int):

    for index, food in enumerate(foods):

        if food.food_id == food_id:

            deleted_food = foods.pop(index)

            return {
                "message": "Food deleted successfully",
                "food": deleted_food
            }

    raise HTTPException(
        status_code=404,
        detail="Food not found"
    )


# POST - Place food order
@app.post("/orders")
def place_order(data: Order):

    for order in orders:
        if order.order_id == data.order_id:
            raise HTTPException(
                status_code=400,
                detail="Order ID already exists"
            )

    if data.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero"
        )

    for index, food in enumerate(foods):

        if food.food_id == data.food_id:

            if food.stock < data.quantity:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient food stock"
                )

            foods[index] = food.model_copy(
                update={"stock": food.stock - data.quantity}
            )

            orders.append(data)

            return {
                "message": "Food order placed successfully",
                "order": data,
                "total_amount": food.price * data.quantity
            }

    raise HTTPException(
        status_code=404,
        detail="Food not found"
    )


# GET - View all orders
@app.get("/orders")
def get_orders():
    return orders


# GET - View order by ID
@app.get("/orders/{order_id}")
def get_order(order_id: int):

    for order in orders:
        if order.order_id == order_id:
            return order

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )


# PUT - Cancel order
@app.put("/orders/{order_id}/cancel")
def cancel_order(order_id: int):

    for index, order in enumerate(orders):

        if order.order_id == order_id:

            food_index = next(
                (i for i, f in enumerate(foods)
                 if f.food_id == order.food_id),
                None
            )

            if food_index is not None:
                food = foods[food_index]

                foods[food_index] = food.model_copy(
                    update={
                        "stock": food.stock + order.quantity
                    }
                )

            cancelled_order = orders.pop(index)

            return {
                "message": "Food order cancelled successfully",
                "order": cancelled_order
            }

    raise HTTPException(
        status_code=404,
        detail="Order not found"
    )
