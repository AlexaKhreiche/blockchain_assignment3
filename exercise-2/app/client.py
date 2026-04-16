from web2_backend import Web2Backend
from web3_backend import Web3Backend
from web3 import Web3

def run_web2():
    backend = Web2Backend()
    backend.setup()

    print("\nAvailable users: admin, alice, bob")
    username = input("Enter web2 username: ").strip()

    while True:
        print("\n=== WEB2 MENU ===")
        print("1. Show events")
        print("2. Buy ticket")
        print("3. Show my tickets")
        print("4. Transfer ticket")
        print("5. List ticket for resale")
        print("6. Show resale listings")
        print("7. Buy resale ticket")
        print("8. Create event (admin only)")
        print("9. Exit")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                events = backend.get_events()
                for e in events:
                    print(f"[{e['id']}] {e['name']} | {e['date']} | Price: {e['price']} | Available: {e['available_tickets']} | Active: {bool(e['active'])}")

            elif choice == "2":
                event_id = int(input("Enter event id: ").strip())
                backend.buy_ticket(username, event_id)
                print("Ticket purchased successfully.")

            elif choice == "3":
                tickets = backend.get_owned_tickets(username)
                for t in tickets:
                    print(f"Ticket {t['id']} | {t['name']} | {t['date']} | Listed: {bool(t['listed_for_resale'])} | Resale price: {t['resale_price']}")

            elif choice == "4":
                ticket_id = int(input("Enter ticket id: ").strip())
                to_username = input("Enter recipient username: ").strip()
                backend.transfer_ticket(username, ticket_id, to_username)
                print("Ticket transferred successfully.")

            elif choice == "5":
                ticket_id = int(input("Enter ticket id: ").strip())
                price = float(input("Enter resale price: ").strip())
                backend.list_for_resale(username, ticket_id, price)
                print("Ticket listed for resale.")

            elif choice == "6":
                listings = backend.get_resale_listings()
                for l in listings:
                    print(f"Ticket {l['id']} | {l['name']} | {l['date']} | Seller: {l['seller']} | Price: {l['resale_price']}")

            elif choice == "7":
                ticket_id = int(input("Enter resale ticket id: ").strip())
                backend.buy_resale_ticket(username, ticket_id)
                print("Resale ticket purchased.")

            elif choice == "8":
                name = input("Event name: ").strip()
                date = input("Event date: ").strip()
                price = float(input("Ticket price: ").strip())
                supply = int(input("Ticket supply: ").strip())
                backend.create_event(username, name, date, price, supply)
                print("Event created successfully.")

            elif choice == "9":
                print("Goodbye.")
                break

            else:
                print("Invalid option.")

        except Exception as e:
            print("Error:", str(e))

def run_web3():
    backend = Web3Backend()

    print("\nIMPORTANT: use a Ganache test account only.")
    user_address = input("Enter Ganache wallet address: ").strip()
    private_key = input("Enter matching private key: ").strip()

    while True:
        print("\n=== WEB3 MENU ===")
        print("1. Show events")
        print("2. Buy primary ticket")
        print("3. Show ticket info")
        print("4. Transfer ticket")
        print("5. List ticket for resale")
        print("6. Buy resale ticket")
        print("7. Exit")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                events = backend.get_events()
                for e in events:
                    print(
                        f"[{e['id']}] {e['name']} | {e['date']} | "
                        f"Price: {Web3.from_wei(e['priceWei'], 'ether')} ETH | "
                        f"Available: {e['availableTickets']} | Active: {e['active']}"
                    )

            elif choice == "2":
                event_id = int(input("Enter event id: ").strip())
                tx_hash, status = backend.buy_primary_ticket(user_address, private_key, event_id)
                print("Transaction sent:", tx_hash)
                print("Success" if status == 1 else "Failed")

            elif choice == "3":
                ticket_id = int(input("Enter ticket id: ").strip())
                ticket = backend.get_ticket(ticket_id)
                print(ticket)

            elif choice == "4":
                ticket_id = int(input("Enter ticket id: ").strip())
                to_address = input("Enter recipient wallet address: ").strip()
                tx_hash, status = backend.transfer_ticket(user_address, private_key, ticket_id, to_address)
                print("Transaction sent:", tx_hash)
                print("Success" if status == 1 else "Failed")

            elif choice == "5":
                ticket_id = int(input("Enter ticket id: ").strip())
                resale_eth = input("Enter resale price in ETH: ").strip()
                resale_wei = backend.w3.to_wei(resale_eth, "ether")
                tx_hash, status = backend.list_for_resale(user_address, private_key, ticket_id, resale_wei)
                print("Transaction sent:", tx_hash)
                print("Success" if status == 1 else "Failed")

            elif choice == "6":
                ticket_id = int(input("Enter ticket id: ").strip())
                tx_hash, status = backend.buy_resale_ticket(user_address, private_key, ticket_id)
                print("Transaction sent:", tx_hash)
                print("Success" if status == 1 else "Failed")

            elif choice == "7":
                print("Goodbye.")
                break

            else:
                print("Invalid option.")

        except Exception as e:
            print("Error:", str(e))

def main():
    print("Choose app mode:")
    print("1. Web2 version")
    print("2. Web3 version")

    mode = input("Enter 1 or 2: ").strip()

    if mode == "1":
        run_web2()
    elif mode == "2":
        run_web3()
    else:
        print("Invalid choice.")

if __name__ == "__main__":
    main()