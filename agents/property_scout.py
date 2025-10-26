"""
Property Scout Agent - Simple Version
Searches for available properties in Auktrafi marketplace
"""
from uagents import Agent, Context, Model
from typing import List, Optional
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment first
from dotenv import load_dotenv
load_dotenv()

# Define message models
class PropertySearchRequest(Model):
    max_price: Optional[int] = None
    location: Optional[str] = None

class PropertySearchResponse(Model):
    properties: List[dict]
    total_found: int
    message: str

# Create the agent
SEED = os.getenv("PROPERTY_SCOUT_SEED", "property_scout_default")

scout = Agent(
    name="property_scout",
    seed=SEED,
    port=8001,
    endpoint=["http://localhost:8001/submit"],
)

print(f"Property Scout Agent Address: {scout.address}")

@scout.on_event("startup")
async def introduce(ctx: Context):
    ctx.logger.info("=" * 50)
    ctx.logger.info("🏠 Property Scout Agent Started!")
    ctx.logger.info(f"📍 Agent Address: {scout.address}")
    ctx.logger.info("=" * 50)

@scout.on_message(model=PropertySearchRequest)
async def search_properties(ctx: Context, sender: str, msg: PropertySearchRequest):
    """Handle property search requests"""
    ctx.logger.info(f"🔍 Search request from {sender}")
    
    try:
        # Import web3 helper here (lazy loading)
        from utils.web3_helper import Web3Helper
        
        web3_helper = Web3Helper(network="sepolia")
        vault_ids = web3_helper.get_all_vaults()
        
        ctx.logger.info(f"✅ Found {len(vault_ids)} total vaults")
        
        properties = []
        
        for vault_id in vault_ids:
            vault_info = web3_helper.get_vault_info(vault_id)
            
            if vault_info:
                price_usd = vault_info['night_price'] / 10**6
                
                # Apply max_price filter if provided
                if msg.max_price and vault_info['night_price'] > msg.max_price:
                    continue
                
                properties.append({
                    'vault_id': vault_id,
                    'price_per_night_usd': price_usd,
                    'details': vault_info['property_details'],
                    'owner': vault_info['owner']
                })
        
        response = PropertySearchResponse(
            properties=properties,
            total_found=len(properties),
            message=f"Found {len(properties)} properties"
        )
        
        await ctx.send(sender, response)
        ctx.logger.info(f"📤 Sent {len(properties)} properties to {sender}")
        
    except Exception as e:
        ctx.logger.error(f"❌ Error: {e}")
        error_response = PropertySearchResponse(
            properties=[],
            total_found=0,
            message=f"Error: {str(e)}"
        )
        await ctx.send(sender, error_response)

@scout.on_interval(period=300.0)  # Every 5 minutes
async def status_update(ctx: Context):
    """Periodic status update"""
    ctx.logger.info("💚 Agent is running...")

if __name__ == "__main__":
    print("\n🚀 Starting Property Scout Agent...")
    print("Press Ctrl+C to stop\n")
    scout.run()
