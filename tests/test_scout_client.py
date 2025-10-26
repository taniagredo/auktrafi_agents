"""
Test client to send search requests to Property Scout Agent
"""
from uagents import Agent, Context, Model
from typing import List, Optional
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

class PropertySearchRequest(Model):
    max_price: Optional[int] = None
    location: Optional[str] = None

class PropertySearchResponse(Model):
    properties: List[dict]
    total_found: int
    message: str

# Create test client
test_client = Agent(
    name="test_client",
    seed="test_client_seed_auktrafi_123",
    port=8002,
    endpoint=["http://localhost:8002/submit"],
)

# Get Property Scout address from env
PROPERTY_SCOUT_ADDRESS = os.getenv("PROPERTY_SCOUT_ADDRESS")

if not PROPERTY_SCOUT_ADDRESS:
    print("❌ Error: PROPERTY_SCOUT_ADDRESS not found in .env")
    print("Please add it to your .env file")
    exit(1)

print(f"🧪 Test Client Address: {test_client.address}")
print(f"📤 Sending to Property Scout: {PROPERTY_SCOUT_ADDRESS}\n")

@test_client.on_event("startup")
async def send_search_request(ctx: Context):
    ctx.logger.info("=" * 50)
    ctx.logger.info("🧪 Test Client Started!")
    ctx.logger.info(f"📍 Client Address: {test_client.address}")
    ctx.logger.info("=" * 50)
    
    await asyncio.sleep(2)  # Wait for connection
    
    ctx.logger.info(f"📤 Sending search request to Property Scout...")
    
    # Create search request
    request = PropertySearchRequest(
        max_price=1000_000_000,  # 1000 PYUSD in wei
        location=None
    )
    
    # Send to Property Scout
    await ctx.send(PROPERTY_SCOUT_ADDRESS, request)
    ctx.logger.info("✅ Search request sent! Waiting for response...")

@test_client.on_message(model=PropertySearchResponse)
async def handle_response(ctx: Context, sender: str, msg: PropertySearchResponse):
    ctx.logger.info("=" * 50)
    ctx.logger.info(f"📨 RESPONSE RECEIVED from {sender[:20]}...")
    ctx.logger.info(f"📊 Message: {msg.message}")
    ctx.logger.info(f"🏠 Total properties found: {msg.total_found}")
    ctx.logger.info("=" * 50)
    
    if msg.total_found > 0:
        ctx.logger.info("\n📋 Properties List:")
        for i, prop in enumerate(msg.properties, 1):
            ctx.logger.info(f"\n  🏠 Property {i}:")
            ctx.logger.info(f"     ID: {prop.get('vault_id', 'N/A')}")
            ctx.logger.info(f"     💰 Price: ${prop.get('price_per_night_usd', 0):.2f} PYUSD/night")
            ctx.logger.info(f"     📝 Details: {prop.get('details', 'N/A')[:80]}...")
            ctx.logger.info(f"     👤 Owner: {prop.get('owner', 'N/A')[:20]}...")
    else:
        ctx.logger.info("\n   ℹ️  No properties found matching criteria")
    
    ctx.logger.info("\n✅ Test completed successfully!")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🚀 Starting Test Client for Property Scout Agent")
    print("=" * 60)
    print("📌 This will send a search request to Property Scout")
    print("⏱️  Waiting for response... (Press Ctrl+C to stop)")
    print("=" * 60 + "\n")
    test_client.run()
