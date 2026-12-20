from flask import Flask, render_template, request
from cryptography.fernet import Fernet
from web3 import Web3
import os
import json
import hashlib

app = Flask(__name__)

# Create encrypted folder
os.makedirs("encrypted", exist_ok=True)

# Encryption key setup
key_file = "secret.key"

if os.path.exists(key_file):
    with open(key_file, "rb") as f:
        key = f.read()
else:
    key = Fernet.generate_key()
    with open(key_file, "wb") as f:
        f.write(key)

cipher = Fernet(key)

# Connect to Ganache
rpc_url = os.environ.get(
    "RPC_URL",
    "http://127.0.0.1:7545"
)

w3 = Web3(Web3.HTTPProvider(rpc_url))

if not w3.is_connected():
    raise Exception("Ganache connection failed!")

print("Ganache connected successfully!")

# Load smart contract ABI
with open("contract_abi.json", "r") as f:
    abi = json.load(f)

# Load contract address
with open("contract_address.txt", "r") as f:
    contract_address = f.read().strip()

contract = w3.eth.contract(
    address=Web3.to_checksum_address(contract_address),
    abi=abi
)

# Get Ganache account
accounts = w3.eth.accounts
account = accounts[0] if accounts else None

print("Account connected:", account)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/encrypt", methods=["POST"])
def encrypt_image():

    image = request.files.get("image")

    if not image or image.filename == "":
        return "Please select an image!"

    image_data = image.read()

    if not image_data:
        return "Selected image is empty!"

    # Generate SHA-256 hash
    image_hash = hashlib.sha256(
        image_data
    ).hexdigest()

    # Encrypt image
    encrypted_data = cipher.encrypt(image_data)

    with open(
        "encrypted/encrypted_image.bin", "wb"
    ) as f:
        f.write(encrypted_data)

    # Save original hash
    with open("original_hash.txt", "w") as f:
        f.write(image_hash)

    # Store hash on blockchain
    tx_hash = contract.functions.storeHash(
        image_hash
    ).transact({
        "from": account
    })

    receipt = w3.eth.wait_for_transaction_receipt(
        tx_hash
    )

    if receipt.status != 1:
        return "Blockchain transaction failed!"

    print("Stored Hash:", image_hash)

    return (
        "Image encrypted successfully! "
        "Hash stored on blockchain: "
        + image_hash
    )


@app.route("/verify", methods=["POST"])
def verify_image():

    image = request.files.get("image")

    if not image or image.filename == "":
        return "Please select an image!"

    image_data = image.read()

    if not image_data:
        return "Selected image is empty!"

    # Generate uploaded image hash
    uploaded_hash = hashlib.sha256(
        image_data
    ).hexdigest()

    print("Uploaded Hash:", uploaded_hash)

    # Read original hash
    if not os.path.exists("original_hash.txt"):
        return "No original image registered!"

    with open("original_hash.txt", "r") as f:
        original_hash = f.read().strip()

    print("Original Hash:", original_hash)

    # Verify hash using blockchain
    result = contract.functions.verifyHash(
        uploaded_hash
    ).call()

    print("Blockchain Result:", result)

    if uploaded_hash == original_hash and result:
        return (
            "Image is ORIGINAL and VERIFIED "
            "on Blockchain!"
        )
    else:
        return (
            "Image has been MODIFIED "
            "or is NOT REGISTERED!"
        )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
