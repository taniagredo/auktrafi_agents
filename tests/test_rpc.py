from web3 import Web3
import os
from dotenv import load_dotenv

load_dotenv()

rpc_url = os.getenv("SEPOLIA_RPC_URL")
print(f"Testing RPC: {rpc_url}")

w3 = Web3(Web3.HTTPProvider(rpc_url))

if w3.is_connected():
    print("✅ Connected to Sepolia!")
    print(f"Latest block: {w3.eth.block_number}")
else:
    print("❌ Failed to connect")
