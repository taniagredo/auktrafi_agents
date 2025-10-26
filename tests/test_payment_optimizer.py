"""
Test Payment Optimizer Agent
"""
from uagents import Agent, Context, Model
from typing import Optional

class OptimizationRequest(Model):
    vault_id: str
    action: str
    amount_pyusd: Optional[float] = None

class OptimizationResponse(Model):
    success: bool
    message: str
    recommendation: Optional[str] = None
    potential_profit: Optional[float] = None
    gas_savings: Optional[float] = None

test_client = Agent(
    name="optimizer_test",
    seed="optimizer_test_101",
    port=8010,
    endpoint=["http://localhost:8010/submit"],
)

PAYMENT_OPTIMIZER_ADDRESS = "agent1qgr5qe7pyml2k6637xy2wgaqejdfvjuj25cwldreavup3q2v6af8srp3279"

@test_client.on_event("startup")
async def send_request(ctx: Context):
    ctx.logger.info("🧪 Testing Payment Optimizer...")
    
    import asyncio
    await asyncio.sleep(2)
    
    request = OptimizationRequest(
        vault_id="property-123",
        action="cede_reservation",
        amount_pyusd=200.0
    )
    
    ctx.logger.info("📤 Requesting optimization...")
    await ctx.send(PAYMENT_OPTIMIZER_ADDRESS, request)

@test_client.on_message(model=OptimizationResponse)
async def handle_response(ctx: Context, sender: str, msg: OptimizationResponse):
    ctx.logger.info("=" * 50)
    ctx.logger.info("📨 OPTIMIZATION RESPONSE")
    ctx.logger.info(f"✅ Success: {msg.success}")
    ctx.logger.info(f"📝 {msg.message}")
    
    if msg.recommendation:
        ctx.logger.info(f"💡 Recommendation: {msg.recommendation}")
    if msg.potential_profit:
        ctx.logger.info(f"💰 Potential Profit: ${msg.potential_profit:.2f}")
    if msg.gas_savings:
        ctx.logger.info(f"⛽ Gas Savings: {msg.gas_savings} ETH")
    
    ctx.logger.info("=" * 50)

if __name__ == "__main__":
    print("\n🚀 Testing Payment Optimizer...")
    test_client.run()
