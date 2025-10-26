"""
Auction Bidder Agent
Monitors and participates in property auctions
"""
from uagents import Agent, Context, Model
from typing import Optional, List
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Message Models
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

class AuctionStatusRequest(Model):
    vault_id: str

class AuctionStatusResponse(Model):
    active_auctions: List[dict]
    total_auctions: int

# Create agent
SEED = os.getenv("AUCTION_BIDDER_SEED", "auction_bidder_default")

bidder = Agent(
    name="auction_bidder",
    seed=SEED,
    port=8005,
    endpoint=["http://localhost:8005/submit"],
)

print(f"Auction Bidder Address: {bidder.address}")

@bidder.on_event("startup")
async def introduce(ctx: Context):
    ctx.logger.info("=" * 50)
    ctx.logger.info("🎯 Auction Bidder Agent Started!")
    ctx.logger.info(f"📍 Agent Address: {bidder.address}")
    ctx.logger.info("=" * 50)

@bidder.on_message(model=BidRequest)
async def handle_bid(ctx: Context, sender: str, msg: BidRequest):
    """Handle bid placement requests"""
    ctx.logger.info(f"💰 Bid request from {sender}")
    ctx.logger.info(f"   Vault: {msg.vault_id}")
    ctx.logger.info(f"   Amount: ${msg.bid_amount_pyusd} PYUSD")
    
    try:
        from utils.web3_helper import Web3Helper
        
        web3_helper = Web3Helper(network="sepolia")
        vault_info = web3_helper.get_vault_info(msg.vault_id)
        
        if not vault_info:
            response = BidResponse(
                success=False,
                message=f"Vault {msg.vault_id} not found"
            )
            await ctx.send(sender, response)
            return
        
        # In real implementation:
        # 1. Get current auction state from sub-vault
        # 2. Verify bid is higher than current highest
        # 3. Approve PYUSD
        # 4. Call placeBid on vault contract
        
        # Simulation
        bid_amount_wei = int(msg.bid_amount_pyusd * 10**6)
        night_price = vault_info['night_price']
        
        if bid_amount_wei < night_price:
            response = BidResponse(
                success=False,
                message=f"Bid too low. Minimum: ${night_price/10**6} PYUSD",
                current_highest_bid=night_price / 10**6
            )
        else:
            response = BidResponse(
                success=True,
                message="Bid placed successfully (simulation)",
                current_highest_bid=msg.bid_amount_pyusd,
                your_position=1
            )
        
        await ctx.send(sender, response)
        ctx.logger.info(f"✅ Bid response sent")
        
    except Exception as e:
        ctx.logger.error(f"❌ Error: {e}")
        error_response = BidResponse(
            success=False,
            message=f"Error: {str(e)}"
        )
        await ctx.send(sender, error_response)

@bidder.on_message(model=AuctionStatusRequest)
async def handle_status(ctx: Context, sender: str, msg: AuctionStatusRequest):
    """Handle auction status requests"""
    ctx.logger.info(f"📊 Status request for {msg.vault_id}")
    
    try:
        # In real implementation: query all sub-vaults for active auctions
        response = AuctionStatusResponse(
            active_auctions=[],
            total_auctions=0
        )
        
        await ctx.send(sender, response)
        ctx.logger.info("✅ Status sent")
        
    except Exception as e:
        ctx.logger.error(f"❌ Error: {e}")

@bidder.on_interval(period=300.0)
async def monitor_auctions(ctx: Context):
    """Monitor active auctions"""
    ctx.logger.info("💚 Monitoring auctions...")

if __name__ == "__main__":
    print("\n🚀 Starting Auction Bidder Agent...")
    print("Press Ctrl+C to stop\n")
    bidder.run()
