"""
Payment Optimizer Agent
Optimizes PYUSD payment flows and distributions
"""
from uagents import Agent, Context, Model
from typing import Optional
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Message Models
class OptimizationRequest(Model):
    vault_id: str
    action: str  # "cede_reservation", "split_payment", "batch_withdraw"
    amount_pyusd: Optional[float] = None

class OptimizationResponse(Model):
    success: bool
    message: str
    recommendation: Optional[str] = None
    potential_profit: Optional[float] = None
    gas_savings: Optional[float] = None

# Create agent
SEED = os.getenv("PAYMENT_OPTIMIZER_SEED", "payment_optimizer_default")

optimizer = Agent(
    name="payment_optimizer",
    seed=SEED,
    port=8009,
    endpoint=["http://localhost:8009/submit"],
)

print(f"Payment Optimizer Address: {optimizer.address}")

@optimizer.on_event("startup")
async def introduce(ctx: Context):
    ctx.logger.info("=" * 50)
    ctx.logger.info("⚡ Payment Optimizer Agent Started!")
    ctx.logger.info(f"📍 Agent Address: {optimizer.address}")
    ctx.logger.info("=" * 50)

@optimizer.on_message(model=OptimizationRequest)
async def handle_optimization(ctx: Context, sender: str, msg: OptimizationRequest):
    """Handle optimization requests"""
    ctx.logger.info(f"⚡ Optimization request: {msg.action}")
    ctx.logger.info(f"   Vault: {msg.vault_id}")
    
    try:
        if msg.action == "cede_reservation":
            # Calculate optimal cession price
            base_price = msg.amount_pyusd if msg.amount_pyusd else 100.0
            recommended_price = base_price * 1.15  # 15% markup
            potential_profit = recommended_price - base_price
            
            response = OptimizationResponse(
                success=True,
                message="Cession price optimized",
                recommendation=f"Recommend ceding at ${recommended_price:.2f} PYUSD",
                potential_profit=potential_profit
            )
            
        elif msg.action == "split_payment":
            # Optimize payment distribution
            response = OptimizationResponse(
                success=True,
                message="Payment split optimized",
                recommendation="Use multi-call for gas savings",
                gas_savings=0.002  # ETH saved
            )
            
        elif msg.action == "batch_withdraw":
            # Batch withdrawal optimization
            response = OptimizationResponse(
                success=True,
                message="Batch withdrawal optimized",
                recommendation="Wait for 5+ transactions to batch",
                gas_savings=0.015
            )
            
        else:
            response = OptimizationResponse(
                success=False,
                message=f"Unknown action: {msg.action}"
            )
        
        await ctx.send(sender, response)
        ctx.logger.info("✅ Optimization sent")
        
    except Exception as e:
        ctx.logger.error(f"❌ Error: {e}")
        error_response = OptimizationResponse(
            success=False,
            message=f"Error: {str(e)}"
        )
        await ctx.send(sender, error_response)

@optimizer.on_interval(period=300.0)
async def status_update(ctx: Context):
    """Periodic status"""
    ctx.logger.info("💚 Payment Optimizer running...")

if __name__ == "__main__":
    print("\n🚀 Starting Payment Optimizer Agent...")
    print("Press Ctrl+C to stop\n")
    optimizer.run()
