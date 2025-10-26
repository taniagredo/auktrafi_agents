"""
Booking Assistant Agent
Helps users create reservations on Auktrafi properties
"""
from uagents import Agent, Context, Model
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Message Models
class BookingRequest(Model):
    vault_id: str
    check_in_timestamp: int  # Unix timestamp
    nights: int
    user_address: str

class BookingResponse(Model):
    success: bool
    message: str
    booking_details: Optional[dict] = None
    estimated_cost: Optional[float] = None  # In PYUSD

# Create agent
SEED = os.getenv("BOOKING_ASSISTANT_SEED", "booking_assistant_default")

assistant = Agent(
    name="booking_assistant",
    seed=SEED,
    port=8003,
    endpoint=["http://localhost:8003/submit"],
)

print(f"Booking Assistant Address: {assistant.address}")

@assistant.on_event("startup")
async def introduce(ctx: Context):
    ctx.logger.info("=" * 50)
    ctx.logger.info("📅 Booking Assistant Agent Started!")
    ctx.logger.info(f"📍 Agent Address: {assistant.address}")
    ctx.logger.info("=" * 50)

@assistant.on_message(model=BookingRequest)
async def handle_booking(ctx: Context, sender: str, msg: BookingRequest):
    """Handle booking requests"""
    ctx.logger.info(f"📥 Booking request from {sender}")
    ctx.logger.info(f"   Vault: {msg.vault_id}")
    ctx.logger.info(f"   Check-in: {msg.check_in_timestamp}")
    ctx.logger.info(f"   Nights: {msg.nights}")
    
    try:
        from utils.web3_helper import Web3Helper
        
        web3_helper = Web3Helper(network="sepolia")
        
        # Get vault info
        vault_info = web3_helper.get_vault_info(msg.vault_id)
        
        if not vault_info:
            response = BookingResponse(
                success=False,
                message=f"Vault {msg.vault_id} not found"
            )
            await ctx.send(sender, response)
            return
        
        # Calculate cost
        night_price = vault_info['night_price']
        total_cost_wei = night_price * msg.nights
        total_cost_pyusd = total_cost_wei / 10**6
        
        ctx.logger.info(f"💰 Estimated cost: ${total_cost_pyusd:.2f} PYUSD")
        
        # In a real implementation, we would:
        # 1. Check availability for those dates
        # 2. Approve PYUSD spending
        # 3. Call createReservation on the vault contract
        # 4. Return access code
        
        # For now, return simulation
        response = BookingResponse(
            success=True,
            message=f"Booking simulation successful for {msg.nights} nights",
            booking_details={
                'vault_id': msg.vault_id,
                'nights': msg.nights,
                'check_in': msg.check_in_timestamp,
                'property_details': vault_info['property_details']
            },
            estimated_cost=total_cost_pyusd
        )
        
        await ctx.send(sender, response)
        ctx.logger.info(f"✅ Booking response sent to {sender}")
        
    except Exception as e:
        ctx.logger.error(f"❌ Error processing booking: {e}")
        error_response = BookingResponse(
            success=False,
            message=f"Error: {str(e)}"
        )
        await ctx.send(sender, error_response)

@assistant.on_interval(period=300.0)
async def status_update(ctx: Context):
    """Periodic status"""
    ctx.logger.info("💚 Booking Assistant running...")

if __name__ == "__main__":
    print("\n🚀 Starting Booking Assistant Agent...")
    print("Press Ctrl+C to stop\n")
    assistant.run()
