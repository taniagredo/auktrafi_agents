"""
Test Property Manager Agent
"""
from uagents import Agent, Context, Model
from typing import Optional

class EarningsRequest(Model):
    vault_id: str
    owner_address: str

class EarningsResponse(Model):
    success: bool
    message: str
    total_earnings_pyusd: Optional[float] = None
    bookings_count: Optional[int] = None
    average_night_rate: Optional[float] = None

test_client = Agent(
    name="manager_test",
    seed="manager_test_789",
    port=8008,
    endpoint=["http://localhost:8008/submit"],
)

PROPERTY_MANAGER_ADDRESS = "agent1qfn9850a2num5clxwkp7t57cemzg9k6vh86qmp4l0x6y75nkjs4k5m5u6dp"

@test_client.on_event("startup")
async def send_request(ctx: Context):
    ctx.logger.info("🧪 Testing Property Manager...")
    
    import asyncio
    await asyncio.sleep(2)
    
    request = EarningsRequest(
        vault_id="miami-beach-house",
        owner_address="0x1234567890123456789012345678901234567890"
    )
    
    ctx.logger.info("📤 Requesting earnings report...")
    await ctx.send(PROPERTY_MANAGER_ADDRESS, request)

@test_client.on_message(model=EarningsResponse)
async def handle_response(ctx: Context, sender: str, msg: EarningsResponse):
    ctx.logger.info("=" * 50)
    ctx.logger.info("📨 EARNINGS REPORT")
    ctx.logger.info(f"✅ Success: {msg.success}")
    ctx.logger.info(f"📝 {msg.message}")
    
    if msg.total_earnings_pyusd:
        ctx.logger.info(f"💰 Total Earnings: ${msg.total_earnings_pyusd}")
    if msg.bookings_count:
        ctx.logger.info(f"📊 Bookings: {msg.bookings_count}")
    if msg.average_night_rate:
        ctx.logger.info(f"📈 Avg Rate: ${msg.average_night_rate}/night")
    
    ctx.logger.info("=" * 50)

if __name__ == "__main__":
    print("\n🚀 Testing Property Manager...")
    test_client.run()
