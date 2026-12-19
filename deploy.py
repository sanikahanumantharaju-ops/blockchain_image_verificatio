import json
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

if not w3.is_connected():
    print("Ganache connection failed!")
    exit()

print("Ganache connected successfully!")

with open("contract_abi.json", "r") as f:
    abi = json.load(f)

with open("contract_bytecode.txt", "r") as f:
    bytecode = f.read()

account = w3.eth.accounts[0]
w3.eth.default_account = account

contract = w3.eth.contract(abi=abi, bytecode=bytecode)

tx_hash = contract.constructor().transact()
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

with open("contract_address.txt", "w") as f:
    f.write(tx_receipt.contractAddress)

print("Smart contract deployed successfully!")
print("Contract address:", tx_receipt.contractAddress)