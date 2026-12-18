import json
import math
from pathlib import Path
from fastmcp import FastMCP

#Creating the MCP server
mcp=FastMCP("TripWise AI Travel Tools")

#Locate the data folder
DATA_DIR = Path(__file__).resolve().parents[2] / "data"

def load_json(filename):
    file_path=DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


@mcp.tool
def search_trains_stays(
    origin: str,
    destination: str
) -> dict:
        """
        Search mock train schedules, hotel options,
        sightseeing activities and estimated expenses
        for a given origin and destination.
        """
        trains=load_json("trains.json")
        hotels=load_json("hotels.json")
        destinations=load_json("destinations.json")

        matching_trains=[
             train for train in trains
             if train["origin"].lower() == origin.strip().lower()
             and train["destination"].lower() == destination.strip().lower()
        ]

        matching_hotels=[
             hotel for hotel in hotels
             if hotel["city"].lower() == destination.strip().lower()
        ]

        destination_info=next(
             city for city in destinations
             if city["city"].lower() == destination.strip().lower()
        )

        if not matching_trains or not matching_hotels or not destination_info:
             return{
                  "status": "error",
                  "message": "No matching trains, hotels, or destination info found."
             }

        return{
             "status":"success",
             "data_source": "Mock travel dataset",
             "origin": origin,
             "destination": destination,
             "trains": matching_trains,
             "hotels": matching_hotels,
             "destination_info": destination_info
        }

@mcp.tool
def check_budget(
     origin:str,
     destination:str,
     train_id: str,
     hotel_id: str,
     activities: list[str],
     travellers: int,
     days: int,
     nights: int,
     budget: int
) -> dict:
    """
    Calculate the total trip cost using mock dataset
    prices and check whether it is within the budget.
    """
    #Validating user inputs
    if travellers<1 or budget <= 0:
         return{
              "status": "error",
              "message": "Invalid travellers or budget"
         }
    if days != 2 or nights !=1:
         return{
              "status": "error",
              "message": "Only two-day, one-night trips are supported"
         }
    if not activities or len(activities) != len(set(activities)):
         return{
              "status":"error",
              "message": "Select at least one activity without duplicates."
         }

    trains=load_json("trains.json")
    hotels=load_json("hotels.json")
    destinations=load_json("destinations.json")

    #Find selected train
    train=next(
         (
              t for t in trains
              if t["train_id"] == train_id
              and t["origin"].lower() == origin.strip().lower()
              and t["destination"].lower() == destination.strip().lower()
         ),
         None
    )

    # Find selected hotel
    hotel = next(
        (
            h for h in hotels
            if h["hotel_id"] == hotel_id
            and h["city"].lower() == destination.strip().lower()
        ),
        None
    )

    # Find destination information
    city = next(
        (
            d for d in destinations
            if d["city"].lower() == destination.strip().lower()
        ),
        None
    )

    if not train or not hotel or not city:
         return{
              "status":"error",
              "message": "Selected train, hotel, or destination information not found."
         }
    # Calculate train cost
    train_cost = train["one_way_fare"] * 2 * travellers

    #Calculate accomodation cost
    rooms=math.ceil(
         travellers / hotel["room_capacity"]
    )

    hotel_cost=(
         hotel["price_per_night"]*rooms*nights
    )

    #Calculate food and local transportation cost
    food_cost=(
         city["food_per_day"]*days*travellers
    )

    local_transport_cost=(
         city["local_transport_per_day"]*days*travellers
    )

    # Create activity price lookup
    activity_prices = {
        activity["name"]: activity["cost"]
        for activity in city["activities"]
    }

    # Validate selected activities
    for activity in activities:
        if activity not in activity_prices:
            return {
                "status": "error",
                "message": f"Unknown activity: {activity}"
            }

     # Calculate sightseeing cost
    activity_cost = sum(
        activity_prices[activity]
        for activity in activities
    ) * travellers

    # Calculate total expenditure
    total_cost = (
        train_cost
        + hotel_cost
        + food_cost
        + local_transport_cost
        + activity_cost
    )

    remaining_budget = budget - total_cost

    within_budget = total_cost <= budget

    # Generate feedback
    if within_budget:
        feedback = "Itinerary is within the budget."
    else:
        feedback = (
            f"Budget exceeded by Rs. {total_cost - budget}. "
            "Select a cheaper train, hotel or activities."
        )

    return {
        "status": "success",
        "budget": budget,
        "total_cost": total_cost,
        "remaining_budget": remaining_budget,
        "within_budget": within_budget,
        "rooms_required": rooms,
        "cost_breakdown": {
            "train": train_cost,
            "hotel": hotel_cost,
            "food": food_cost,
            "local_transport": local_transport_cost,
            "activities": activity_cost
        },
        "feedback": feedback
    }

if __name__=="__main__":
     mcp.run(transport="stdio")

    