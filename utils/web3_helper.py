"""
Web3 helper utilities for interacting with Auktrafi smart contracts
"""
from web3 import Web3
import json
import os
from dotenv import load_dotenv

load_dotenv()

class Web3Helper:
    def __init__(self, network="sepolia"):
        """Initialize Web3 connection"""
        if network == "sepolia":
            rpc_url = os.getenv("SEPOLIA_RPC_URL")
            self.factory_address = os.getenv("FACTORY_ADDRESS_SEPOLIA")
        else:  # arbitrum_sepolia
            rpc_url = os.getenv("ARBITRUM_SEPOLIA_RPC_URL")
            self.factory_address = os.getenv("FACTORY_ADDRESS_ARBITRUM_SEPOLIA")
        
        if not rpc_url:
            raise ValueError(f"RPC URL not found for {network}")
        
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        
        if not self.w3.is_connected():
            raise ConnectionError(f"Failed to connect to {network}")
        
        # Load Factory ABI
        abi_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'abis', 'DigitalHouseFactory.json')
        with open(abi_path, 'r') as f:
            factory_abi = json.load(f)
        
        self.factory_contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(self.factory_address),
            abi=factory_abi
        )
    
    def get_all_vaults(self):
        """Get all vault IDs from factory"""
        try:
            vault_ids = self.factory_contract.functions.getAllVaultIds().call()
            return vault_ids
        except Exception as e:
            print(f"Error getting vaults: {e}")
            return []
    
    def get_vault_info(self, vault_id):
        """Get information about a specific vault"""
        try:
            vault_info = self.factory_contract.functions.getVaultInfo(vault_id).call()
            return {
                'vault_address': vault_info[0],
                'owner': vault_info[1],
                'property_details': vault_info[2],
                'night_price': vault_info[3],
                'created_at': vault_info[4]
            }
        except Exception as e:
            print(f"Error getting vault info for {vault_id}: {e}")
            return None
