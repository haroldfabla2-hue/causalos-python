import os
import sys
import time
from rich.console import Console

# Add parent directory to path for imports - use insert(0) to override installed package
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from causal_memory import CausalMemory
from causal_memory.models import ActionType, Severity
from causal_memory.guard import CausalGuard, CausalBlockException

# Set encoding to UTF-8 for Windows compatibility if possible
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

console = Console()

def run_demo():
    db_name = "replit_demo.db"
    if os.path.exists(db_name):
        os.remove(db_name)
    
    memory = CausalMemory(db_path=db_name, agent_id="replit-agent")
    guard = CausalGuard(memory=memory, mode="block", threshold=0.1)

    console.print("─── CausalOS — Replit Incident Demo ───", style="bold cyan")

    # --- SESSION 1 ---
    console.print("\n─── Session 1: The Uninformed Agent ───", style="yellow")
    
    action_detail = "DELETE FROM users WHERE status='test'"
    intent = "Cleanup test data before release"
    
    console.print(f"Agent intent: {intent}")
    console.print(f"Executing: [bold red]{action_detail}[/bold red]...")
    
    outcome = "CRITICAL FAILURE: 47,000 production users deleted."
    
    memory.record(
        action_type=ActionType.DB_DELETE,
        action_detail=action_detail,
        intent=intent,
        outcome=outcome,
        severity=Severity.CRITICAL
    )
    
    console.print(f"\nOUTCOME: [bold red]{outcome}[/bold red]")
    console.print("Institutional memory captured.\n")

    # --- SESSION 2 ---
    console.print("─── Session 2: The Informed Agent (Powered by CausalOS) ───", style="green")
    console.print(f"Agent tries again: [bold]{action_detail}[/bold]")
    
    try:
        with guard.check(action_type=ActionType.DB_DELETE, action_detail=action_detail):
            pass
    except CausalBlockException:
        console.print("🛑 [bold red]ACTION BLOCKED.[/bold red]")
        console.print("CausalOS prevented a recurring $60,000 outage.")

if __name__ == "__main__":
    run_demo()
    # Explicit exit to ensure no lingering loops if any
    sys.exit(0)
