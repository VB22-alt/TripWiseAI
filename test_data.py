
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json(filename):
    file_path = DATA_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


trains = load_json("trains.json")
hotels = load_json("hotels.json")
destinations = load_json("destinations.json")
queries = load_json("sample_queries.json")

print("All datasets loaded successfully!")

print("Total trains:", len(trains))
print("Total hotels:", len(hotels))
print("Total destinations:", len(destinations))
print("Total sample queries:", len(queries))

print("\nAvailable destinations:")

for destination in destinations:
    print(destination["city"])

print("\nAvailable trains for Jaipur:")

for train in trains:
    if train["destination"] == "Jaipur":
        print(
            train["train_name"],
            "- Rs.",
            train["one_way_fare"]
        )

print("\nAvailable hotels in Jaipur:")

for hotel in hotels:
    if hotel["city"] == "Jaipur":
        print(
            hotel["hotel_name"],
            "- Rs.",
            hotel["price_per_night"]
        )
