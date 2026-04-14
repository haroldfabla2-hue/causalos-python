# Causal Guard

The **Causal Guard** is a proactive safety layer that uses Causal Memory to intercept risky actions before they happen.

## How it Works

The guard performs a "pre-flight" check by recalling past incidents related to an intended action. If the similarity exceeds a defined threshold and high-severity incidents are found, the guard can either warn the user, log the risk, or block the action entirely.

## Basic Usage

You can use the guard as a context manager:

```python
from causal_memory import CausalMemory
from causal_memory.guard import CausalGuard, CausalBlockException
from causal_memory.models import ActionType

memory = CausalMemory()
guard = CausalGuard(memory=memory, mode="block", threshold=0.7)

action_detail = "DELETE FROM production.users"

try:
    with guard.check(action_type=ActionType.DB_DELETE, action_detail=action_detail):
        # Your dangerous logic here
        print("Executing safely...")
except CausalBlockException as e:
    print(f"🛑 Execution prevented: {e}")
```

## Guard Modes

| Mode | Description |
| :--- | :--- |
| `audit` | Only logs the risk to the console/log files. Does not interrupt execution. |
| `warn` | Prints a high-visibility warning but allows the action to proceed. |
| `block` | Raises a `CausalBlockException` if high-risk incidents are detected. |

## Decorator Usage

For a cleaner syntax, use the `@guard.before_action` decorator on your agent's tool functions.

```python
@guard.before_action(action_type=ActionType.SHELL)
def execute_system_command(command: str):
    # This function will be automatically checked by CausalOS
    os.system(command)
```

## Threshold Tuning

- **Higher Threshold (e.g., 0.9)**: More conservative. Only fails if the action is almost identical to a past disaster.
- **Lower Threshold (e.g., 0.4)**: More aggressive. Might block actions that are vaguely similar to past issues (useful for highly sensitive environments).

## Fail-Safe Mode

By default, `fail_safe=True` ensures that if CausalOS itself has an issue (e.g., DB disconnected), the guard will allow the action to proceed rather than blocking work. For critical security environments, set `fail_safe=False`.
