import csv
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# Initialize the LLM
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
    max_retries=3
)

# Bakery menu and prices
MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80
}


# Calculate the order total
def calculate_total(item, qty):
    item = item.lower().strip()

    if item not in MENU:
        raise ValueError(f"{item} is not available in the menu.")

    return MENU[item] * qty


# Save an approved order to CSV
def save_order(name, item, qty, date, eggless, total):
    os.makedirs("data", exist_ok=True)

    file_path = "data/orders.csv"

    file_exists = os.path.exists(file_path)

    with open(file_path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["name", "item", "qty", "date", "eggless", "total"]
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow({
            "name": name,
            "item": item,
            "qty": qty,
            "date": date,
            "eggless": eggless,
            "total": total
        })

    return "Order saved successfully!"