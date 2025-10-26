"""
Test client for Booking Assistant
"""
from uagents import Agent, Context, Model
from typing import Optional
import time

class BookingRequest(Model):
    vault_id: str
    check_in_timestamp: int
    nights: int
    user_address: str

class BookingResponse(Model):
    success: bool
    message: str
    booking_details: Optional[dict] = None
    estimated_cost: Optional[float] = None

test_client = Agent(
    name="booking_test_client",
    seed="booking_test_seed_123",
    port=8004,
    endpoint=["http://localhost:8004/submit"],
)

# Booking Assistant address (will be generated when you run it)
BOOKING_ASSISTANT_ADDRESS = "agent1qfcqst8lnf4j8nwtnaxpn48q25f0nfw3mdghldwxyy2spa34yxduzn02865"

print(f"Test Client Address: {test_client.address}")

@test_client.on_event("startup")
async def send_booking_request(ctx: Context):
    ctx.logger.info("🧪 Booking Test Client Started!")
    
    import asyncio
    await asyncio.sleep(2)
    
    # Create booking request
    # Check-in: tomorrow
    tomorrow = int(time.time()) + 86400
    
    request = BookingRequest(
        vault_id="test-vault-1",
        check_in_timestamp=tomorrow,
        nights=3,
        user_address="0x1234567890123456789012345678901234567890"
    )
    
    ctx.logger.info(f"📤 Sending booking request...")
    await ctx.send(BOOKING_ASSISTANT_ADDRESS, request)
    ctx.logger.info("✅ Request sent!")

@test_client.on_message(model=BookingResponse)
async def handle_response(ctx: Context, sender: str, msg: BookingResponse):
    ctx.logger.info("=" * 50)
    ctx.logger.info(f"📨 BOOKING RESPONSE")
    ctx.logger.info(f"✅ Success: {msg.success}")
    ctx.logger.info(f"📝 Message: {msg.message}")
    
    if msg.estimated_cost:
        ctx.logger.info(f"💰 Estimated Cost: ${msg.estimated_cost:.2f} PYUSD")
    
    if msg.booking_details:
        ctx.logger.info(f"📋 Details:")
        for key, value in msg.booking_details.items():
            ctx.logger.info(f"   {key}: {value}")
    
    ctx.logger.info("=" * 50)

if __name__ == "__main__":
    print("\n🚀 Testing Booking Assistant...")
    print("Press Ctrl+C to stop\n")
    test_client.run()
