
from fastapi import FastAPI
from datetime import datetime

app = FastAPI()

# Temporary food database
food_items = {
    1: {
        "donor_name": "Hyderabad Food Kitchen",
        "food_name": "Vegetable Rice",
        "quantity": 50,
        "location": "Kukatpally",
        "pickup_deadline": "2026-12-24 18:00",
        "notes": "Vegetarian food",
        "status": "Available"
    },
    2: {
        "donor_name": "Fresh Restaurant",
        "food_name": "Chapati and Curry",
        "quantity": 30,
        "location": "Miyapur",
        "pickup_deadline": "2026-12-24 19:00",
        "notes": "Freshly prepared",
        "status": "Available"
    }
}

# Temporary request database
food_requests = {}

# Generate IDs
food_id_counter = 3
request_id_counter = 1


# GET - View all food donations
@app.get("/food")
def get_food():
    return food_items


# GET - View one food donation
@app.get("/food/{food_id}")
def get_one_food(food_id: int):
    if food_id in food_items:
        return food_items[food_id]

    return {"message": "Food donation not found"}


# POST - Add food donation
@app.post("/food")
def add_food(
    donor_name: str,
    food_name: str,
    quantity: int,
    location: str,
    pickup_deadline: str,
    notes: str = ""
):
    global food_id_counter

    if quantity <= 0:
        return {"message": "Quantity must be greater than zero"}

    try:
        deadline = datetime.fromisoformat(pickup_deadline)

        if deadline <= datetime.now():
            return {"message": "Pickup deadline must be in the future"}

    except ValueError:
        return {"message": "Invalid pickup deadline"}

    food_items[food_id_counter] = {
        "donor_name": donor_name,
        "food_name": food_name,
        "quantity": quantity,
        "location": location,
        "pickup_deadline": pickup_deadline,
        "notes": notes,
        "status": "Available"
    }

    food_id_counter += 1

    return {"message": "Food donation added successfully"}


# POST - Request food
@app.post("/food/{food_id}/request")
def request_food(
    food_id: int,
    organization_name: str,
    contact: str,
    requested_quantity: int
):
    global request_id_counter

    if food_id not in food_items:
        return {"message": "Food donation not found"}

    if food_items[food_id]["status"] != "Available":
        return {"message": "Food is not available"}

    if requested_quantity <= 0:
        return {"message": "Invalid requested quantity"}

    if requested_quantity > food_items[food_id]["quantity"]:
        return {"message": "Requested quantity exceeds available food"}

    food_requests[request_id_counter] = {
        "food_id": food_id,
        "food_name": food_items[food_id]["food_name"],
        "organization_name": organization_name,
        "contact": contact,
        "requested_quantity": requested_quantity,
        "status": "Pending"
    }

    request_id_counter += 1

    return {"message": "Food request submitted successfully"}


# GET - View all requests
@app.get("/requests")
def get_requests():
    return food_requests


# PUT - Approve or reject food request
@app.put("/requests/{request_id}")
def update_request(request_id: int, status: str):

    if request_id not in food_requests:
        return {"message": "Request not found"}

    request = food_requests[request_id]

    if request["status"] != "Pending":
        return {"message": "Request already processed"}

    if status not in ["Approved", "Rejected"]:
        return {"message": "Invalid request status"}

    if status == "Approved":

        food_id = request["food_id"]
        food = food_items[food_id]

        if food["status"] != "Available":
            return {"message": "Food is no longer available"}

        if request["requested_quantity"] > food["quantity"]:
            return {"message": "Not enough food available"}

        food["quantity"] -= request["requested_quantity"]

        if food["quantity"] == 0:
            food["status"] = "Reserved"

    request["status"] = status

    return {"message": f"Request {status.lower()} successfully"}


# PUT - Mark food as collected
@app.put("/requests/{request_id}/collect")
def collect_food(request_id: int):

    if request_id not in food_requests:
        return {"message": "Request not found"}

    request = food_requests[request_id]

    if request["status"] != "Approved":
        return {"message": "Only approved requests can be collected"}

    request["status"] = "Collected"

    return {"message": "Food marked as collected successfully"}


# GET - Dashboard statistics
@app.get("/dashboard")
def dashboard():

    total_donations = len(food_items)

    available_donations = sum(
        1 for food in food_items.values()
        if food["status"] == "Available"
    )

    total_requests = len(food_requests)

    approved_requests = sum(
        1 for request in food_requests.values()
        if request["status"] in ["Approved", "Collected"]
    )

    return {
        "total_donations": total_donations,
        "available_donations": available_donations,
        "total_requests": total_requests,
        "approved_requests": approved_requests
    }
