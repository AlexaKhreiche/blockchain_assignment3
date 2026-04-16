import json
from pathlib import Path
from web3 import Web3

GANACHE_URL = "http://127.0.0.1:7545"
CHAIN_ID = 1337  # Default Ganache chain id in many setups

BASE_DIR = Path(__file__).resolve().parent
CONTRACT_INFO_PATH = BASE_DIR / "contract_info.json"

def load_contract_info():
    with open(CONTRACT_INFO_PATH, "r") as f:
        return json.load(f)

def connect_web3():
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
    if not w3.is_connected():
        raise ConnectionError("Could not connect to Ganache.")
    return w3

def load_contract(w3):
    info = load_contract_info()
    contract = w3.eth.contract(
        address=Web3.to_checksum_address(info["address"]),
        abi=info["abi"]
    )
    return contract

def print_products(contract):
    count = contract.functions.getProductCount().call()
    print("\n=== Available Products ===")
    for i in range(count):
        product = contract.functions.getProduct(i).call()
        print(
            f"[{product[0]}] {product[1]} | "
            f"Price: {Web3.from_wei(product[2], 'ether')} ETH | "
            f"Stock: {product[3]} | "
            f"Active: {product[4]}"
        )

def print_owned_items(contract, user_address):
    count = contract.functions.getProductCount().call()
    print(f"\n=== Items owned by {user_address} ===")
    for i in range(count):
        product = contract.functions.getProduct(i).call()
        qty = contract.functions.getOwnedQuantity(user_address, i).call()
        print(f"{product[1]}: {qty}")

def buy_product(w3, contract, user_address, private_key, product_id, quantity):
    product = contract.functions.getProduct(product_id).call()
    total_price = product[2] * quantity

    nonce = w3.eth.get_transaction_count(user_address)

    tx = contract.functions.buyProduct(product_id, quantity).build_transaction({
        "from": user_address,
        "value": total_price,
        "gas": 300000,
        "gasPrice": w3.to_wei("2", "gwei"),
        "nonce": nonce,
        "chainId": CHAIN_ID
    })

    signed_tx = w3.eth.account.sign_transaction(tx, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_tx.raw_transaction)
    print("\nTransaction sent:", tx_hash.hex())

    receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    if receipt.status == 1:
        print("Purchase successful.")
    else:
        print("Purchase failed.")

def main():
    print("Connecting to Ganache...")
    w3 = connect_web3()
    contract = load_contract(w3)

    print("Connected.")
    print("\nIMPORTANT: use a Ganache test account only.")
    user_address = input("Enter your Ganache wallet address: ").strip()
    private_key = input("Enter the matching private key: ").strip()

    while True:
        print("\n=== MENU ===")
        print("1. Show products")
        print("2. Buy product")
        print("3. Show my owned items")
        print("4. Exit")

        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                print_products(contract)

            elif choice == "2":
                print_products(contract)
                product_id = int(input("Enter product id: ").strip())
                quantity = int(input("Enter quantity: ").strip())
                buy_product(w3, contract, user_address, private_key, product_id, quantity)

            elif choice == "3":
                print_owned_items(contract, user_address)

            elif choice == "4":
                print("Goodbye.")
                break

            else:
                print("Invalid option.")

        except Exception as e:
            print("Error:", str(e))

if __name__ == "__main__":
    main()