from langgraph.types import Command
from graph import graph


def main():

    print("\n🍰 Welcome to Sweet Crumbs Home Bakery Agent!")
    print("Type 'exit' to stop.\n")

    while True:

        message = input("Customer message: ")

        if message.lower().strip() == "exit":
            print("Goodbye!")
            break

        # Create a unique thread for this order
        config = {
            "configurable": {
                "thread_id": str(id(message) + len(message))
            }
        }

        # Start the graph
        result = graph.invoke(
            {"message": message},
            config=config
        )

        # Check if the graph is paused for approval
        if "__interrupt__" in result:

            interrupt_data = result["__interrupt__"][0].value

            order = interrupt_data["order"]

            print("\n--- OWNER APPROVAL REQUIRED ---")
            print(f"Customer: {order['name']}")
            print(f"Item: {order['item']}")
            print(f"Quantity: {order['qty']}")
            print(f"Delivery date: {order['date']}")
            print(f"Eggless: {order['eggless']}")
            print(f"Total: ₹{order['total']}")

            answer = input("\nApprove this order? (yes/no): ")

            # Resume graph with owner's decision
            result = graph.invoke(
                Command(resume=answer),
                config=config
            )

            print("\n", result["reply"])

        else:
         print("\n", result.get(
         "reply",
         "Order could not be processed."
            ))


if __name__ == "__main__":
    main()