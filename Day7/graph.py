
from typing import TypedDict, Literal
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from tools import llm, MENU, save_order, calculate_total
from inventory_agent import check_stock, update_stock


# 1. Structured order schema
class Order(BaseModel):
    name: str = Field(description="Customer name")
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(ge=1)
    date: str = Field(description="Delivery date")
    eggless: Literal["yes", "no"]


# 2. Shared state
class BakeryState(TypedDict):
    message: str
    order: dict
    approved: str
    inventory_ok: bool
    reply: str


# 3. Sales Agent
def sales_node(state: BakeryState):

    extractor = llm.with_structured_output(Order)

    order = extractor.invoke(
        f"""
        Extract the bakery order from the customer message.

        Available menu:
        {MENU}

        Customer message:
        {state['message']}

        Extract:
        - name
        - item
        - qty
        - delivery date
        - eggless preference (yes or no)
        """
    )

    order_dict = order.model_dump()

    order_dict["total"] = calculate_total(
        order_dict["item"],
        order_dict["qty"]
    )

    return {"order": order_dict}


# 4. Inventory Agent
def inventory_node(state: BakeryState):

    order = state["order"]

    available, message = check_stock(
        order["item"],
        order["qty"]
    )

    if not available:
        return {
            "inventory_ok": False,
            "reply": (
                f"Sorry {order['name']}, "
                f"your order cannot be processed. {message}"
            )
        }

    print("\n--- INVENTORY CHECK ---")
    print(message)

    return {"inventory_ok": True}


# 5. Owner Approval Agent
def owner_approval_node(state: BakeryState):

    order = state["order"]

    decision = interrupt(
        {
            "message": "Owner approval required",
            "order": order
        }
    )

    return {
        "approved": str(decision).lower().strip()
    }


# 6. Operations Agent
def operations_node(state: BakeryState):

    order = state["order"]

    # Update stock only after owner approval
    updated = update_stock(
        order["item"],
        order["qty"]
    )

    if not updated:
        return {
            "reply": (
                "Sorry, stock is no longer available. "
                "Order was not saved."
            )
        }

    # Save approved order
    save_order(
        name=order["name"],
        item=order["item"],
        qty=order["qty"],
        date=order["date"],
        eggless=order["eggless"],
        total=order["total"]
    )

    return {
        "reply": (
            f"Order confirmed for {order['name']}! "
            f"{order['qty']} {order['item']} ordered. "
            f"Total: ₹{order['total']}. "
            f"Delivery date: {order['date']}. "
            f"Inventory updated successfully!"
        )
    }


# 7. Decline Agent
def decline_node(state: BakeryState):

    return {
        "reply": "Sorry, the owner declined this order. "
                 "Inventory remains unchanged."
    }


# 8. Routing after inventory check
def route_after_inventory(state: BakeryState):

    if state["inventory_ok"]:
        return "owner_approval"

    return "out_of_stock"


# 9. Routing after owner approval
def route_after_approval(state: BakeryState):

    if state["approved"] in ["yes", "y"]:
        return "operations"

    return "decline"


# 10. Out of stock node
def out_of_stock_node(state: BakeryState):

    return {"reply": state["reply"]}


# 11. Build graph
builder = StateGraph(BakeryState)

builder.add_node("sales", sales_node)
builder.add_node("inventory", inventory_node)
builder.add_node("owner_approval", owner_approval_node)
builder.add_node("operations", operations_node)
builder.add_node("decline", decline_node)
builder.add_node("out_of_stock", out_of_stock_node)

builder.add_edge(START, "sales")
builder.add_edge("sales", "inventory")

builder.add_conditional_edges(
    "inventory",
    route_after_inventory,
    {
        "owner_approval": "owner_approval",
        "out_of_stock": "out_of_stock"
    }
)

builder.add_conditional_edges(
    "owner_approval",
    route_after_approval,
    {
        "operations": "operations",
        "decline": "decline"
    }
)

builder.add_edge("operations", END)
builder.add_edge("decline", END)
builder.add_edge("out_of_stock", END)


# 12. Compile graph
checkpointer = InMemorySaver()

graph = builder.compile(
    checkpointer=checkpointer
)
