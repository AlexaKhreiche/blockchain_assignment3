import json
from pathlib import Path
from web3 import Web3

GANACHE_URL = "http://127.0.0.1:7545"
CHAIN_ID = 1337

BASE_DIR = Path(__file__).resolve().parent
CONTRACT_INFO_PATH = BASE_DIR / "contract_info.json"

class Web3Backend:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
        if not self.w3.is_connected():
            raise ConnectionError("Could not connect to Ganache.")

        with open(CONTRACT_INFO_PATH, "r") as f:
            info = json.load(f)

        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(info["address"]),
            abi=info["abi"]
        )

    def get_events(self):
        event_count = self.contract.functions.getEventCount().call()
        events = []
        for i in range(event_count):
            e = self.contract.functions.getEvent(i).call()
            events.append({
                "id": e[0],
                "name": e[1],
                "date": e[2],
                "priceWei": e[3],
                "availableTickets": e[4],
                "active": e[5]
            })
        return events

    def buy_primary_ticket(self, user_address, private_key, event_id):
        event = self.contract.functions.getEvent(event_id).call()
        price = event[3]

        nonce = self.w3.eth.get_transaction_count(user_address)
        tx = self.contract.functions.buyPrimaryTicket(event_id).build_transaction({
            "from": user_address,
            "value": price,
            "gas": 400000,
            "gasPrice": self.w3.to_wei("2", "gwei"),
            "nonce": nonce,
            "chainId": CHAIN_ID
        })

        signed_tx = self.w3.eth.account.sign_transaction(tx, private_key=private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return tx_hash.hex(), receipt.status

    def get_ticket(self, ticket_id):
        t = self.contract.functions.getTicket(ticket_id).call()
        return {
            "id": t[0],
            "eventId": t[1],
            "owner": t[2],
            "listedForResale": t[3],
            "resalePriceWei": t[4]
        }

    def transfer_ticket(self, user_address, private_key, ticket_id, to_address):
        nonce = self.w3.eth.get_transaction_count(user_address)
        tx = self.contract.functions.transferTicket(ticket_id, to_address).build_transaction({
            "from": user_address,
            "gas": 400000,
            "gasPrice": self.w3.to_wei("2", "gwei"),
            "nonce": nonce,
            "chainId": CHAIN_ID
        })

        signed_tx = self.w3.eth.account.sign_transaction(tx, private_key=private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return tx_hash.hex(), receipt.status

    def list_for_resale(self, user_address, private_key, ticket_id, resale_price_wei):
        nonce = self.w3.eth.get_transaction_count(user_address)
        tx = self.contract.functions.listTicketForResale(ticket_id, resale_price_wei).build_transaction({
            "from": user_address,
            "gas": 400000,
            "gasPrice": self.w3.to_wei("2", "gwei"),
            "nonce": nonce,
            "chainId": CHAIN_ID
        })

        signed_tx = self.w3.eth.account.sign_transaction(tx, private_key=private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return tx_hash.hex(), receipt.status

    def buy_resale_ticket(self, user_address, private_key, ticket_id):
        ticket = self.contract.functions.getTicket(ticket_id).call()
        resale_price = ticket[4]

        nonce = self.w3.eth.get_transaction_count(user_address)
        tx = self.contract.functions.buyResaleTicket(ticket_id).build_transaction({
            "from": user_address,
            "value": resale_price,
            "gas": 400000,
            "gasPrice": self.w3.to_wei("2", "gwei"),
            "nonce": nonce,
            "chainId": CHAIN_ID
        })

        signed_tx = self.w3.eth.account.sign_transaction(tx, private_key=private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
        return tx_hash.hex(), receipt.status