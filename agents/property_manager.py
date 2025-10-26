"""
Property Manager Agent
Helps property owners manage their vaults and earnings
"""
from uagents import Agent, Context, Model
from typing import Optional, List
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

# Message Models
class EarningsRequest(Model):
    vault_id: str
    owner_address: str

class EarningsResponse(Model):
    success: bool
    message: str
    total_earnings_pyusd: Optional[float] = None
    bookings_count: Optional[int] = None
    average_night_rate: Optional[float] = None

class WithdrawRequest(Model):
    vault_id: str
    owner_address: str
    amount_pyusd: Optional[float] = None  # None = withdraw all

class WithdrawResponse(Model):
    success: bool
    message: str
    withdrawn_amount: Optional[float] = None

# Create agent
SEED = os.getenv("PROPERTY_MANAGER_SEED", "property_manager_default")

manager = Agent(
    name="property_manager",
    seed=SEED,
    port=8007,
    endpoint=["http://localhost:8007/submit"],
)

print(f"Property Manager Address: {manager.address}")

@manager.on_event("startup")
async def introduce(ctx: Context):
    ctx.logger.info("=" * 50)
    ctx.logger.info("🏢 Property Manager Agent Started!")
    ctx.logger.info(f"📍 Agent Address: {manager.address}")
    ctx.logger.info("=" * 50)

@manager.on_message(model=EarningsRequest)
async def handle_earnings(ctx: Context, sender: str, msg: EarningsRequest):
    """Handle earnings inquiry"""
    ctx.logger.info(f"💰 Earnings request for {msg.vault_id}")
    
    try:
        from utils.web3_helper import Web3Helper
        
        web3_helper = Web3Helper(network="sepolia")
        vault_info = web3_helper.get_vault_info(msg.vault_id)
        
        if not vault_info:
            response = EarningsResponse(
                success=False,
                message=f"Vault {msg.vault_id} not found"
            )
            await ctx.send(sender, response)
            return
        
        # In real implementation:
        # Query vault contract for earnings balance
        # Count completed bookings
        # Calculate statistics
        
        # Simulation
        response = EarningsResponse(
            success=True,
            message="Earnings summary (simulation)",
            total_earnings_pyusd=1250.50,
            bookings_count=5,
            average_night_rate=vault_info['night_price'] / 10**6
        )
        
        await ctx.send(sender, response)
        ctx.logger.info(f"✅ Earnings report sent")
        
    except Exception as e:
        ctx.logger.error(f"❌ Error: {e}")
        error_response = EarningsResponse(
            success=False,
            message=f"Error: {str(e)}"
        )
        await ctx.send(sender, error_response)

@manager.on_message(model=WithdrawRequest)
async def handle_withdraw(ctx: Context, sender: str, msg: WithdrawRequest):
    """Handle withdrawal request"""
    ctx.logger.info(f"💸 Withdraw request for {msg.vault_id}")
    ctx.logger.info(f"   Amount: {msg.amount_pyusd if msg.amount_pyusd else 'ALL'}")
    
    try:
        from utils.web3_helper import Web3Helper
        
        web3_helper = Web3Helper(network="sepolia")
        vault_info = web3_helper.get_vault_info(msg.vault_id)
        
        if not vault_info:
            response = WithdrawResponse(
                success=False,
                message=f"Vault {msg.vault_id} not found"
            )
            await ctx.send(sender, response)
            return
        
        # Verify owner
        if vault_info['owner'].lower() != msg.owner_address.lower():
            response = WithdrawResponse(
                success=False,
                message="Not the vault owner"
            )
            await ctx.send(sender, response)
            return
        
        # In real implementation:
        # Call withdrawEarnings on vault contract
        
        # Simulation
        withdrawn = msg.amount_pyusd if msg.amount_pyusd else 1250.50
        
        response = WithdrawResponse(
            success=True,
            message="Withdrawal successful (simulation)",
            withdrawn_amount=withdrawn
        )
        
        await ctx.send(sender, response)
        ctx.logger.info(f"✅ Withdrawal processed")
        
    except Exception as e:
        ctx.logger.error(f"❌ Error: {e}")
        error_response = WithdrawResponse(
            success=False,
            message=f"Error: {str(e)}"
        )
        await ctx.send(sender, error_response)

@manager.on_interval(period=300.0)
async def status_update(ctx: Context):
    """Periodic status"""
    ctx.logger.info("💚 Property Manager running...")

if __name__ == "__main__":
    print("\n🚀 Starting Property Manager Agent...")
    print("Press Ctrl+C to stop\n")
    manager.run()
