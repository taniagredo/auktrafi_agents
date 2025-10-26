"""
Test client for Auction Bidder
"""
from uagents import Agent, Context, Model
from typing import Optional

class BidRequest(Model):
    vault_id: str
    sub_vault_address: str
    bid_amount_pyusd: float
    user_address: str

class BidResponse(Model):
    success: bool
    message: str
    current_highest_bid: Optional[float] = None
    your_position: Optional[int] = None

test_client = Agent(
    name="bidder_test_client",
    seed="bidder_test_seed_456",
    port=8006,
    endpoint=["http://localhost:8006/submit"],
)

AUCTION_BIDDER_ADDRESS = "agent1qfaset6k5usvwkxh75l9dgl64xv567x2g4ege6anklmpm66e4rjjzn0my3r"

print(f"Test Client: {test_client.address}")

@test_client.on_event("startup")
async def send_bid(ctx: Context):
    ctx.logger.info("🧪 Bidder Test Started!")
    
    import asyncio
    await asyncio.sleep(2)
    
    request = BidRequest(
        vault_id="property-miami-001",
        sub_vault_address="0x0000000000000000000000000000000000000000",
        bid_amount_pyusd=150.0,
        user_address="0x1234567890123456789012345678901234567890"
    )
    
    ctx.logger.info(f"📤 Placing bid of ${request.bid_amount_pyusd} PYUSD")
    await ctx.send(AUCTION_BIDDER_ADDRESS, request)

@test_client.on_message(model=BidResponse)
async def handle_response(ctx: Context, sender: str, msg: BidResponse):
    ctx.logger.info("=" * 50)
    ctx.logger.info(f"📨 BID RESPONSE")
    ctx.logger.info(f"✅ Success: {msg.success}")
    ctx.logger.info(f"📝 Message: {msg.message}")
    
    if msg.current_highest_bid:
        ctx.logger.info(f"💰 Highest Bid: ${msg.current_highest_bid}")
    if msg.your_position:
        ctx.logger.info(f"🏆 Your Position: #{msg.your_position}")
    
    ctx.logger.info("=" * 50)

if __name__ == "__main__":
    print("\n🚀 Testing Auction Bidder...")
    test_client.run()
