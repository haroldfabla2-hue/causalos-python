# Core Concepts

CausalOS is built around a few central primitives that define how agents remember and reason about their impact on the world.

## Causal Records

A **Causal Record** is the fundamental unit of memory in CausalOS. It captures a specific moment in time when an agent performed an action.

Key fields in a record:
- **Action Type**: The category of the action (e.g., `DB_WRITE`, `SHELL`, `API_CALL`).
- **Action Detail**: A semantic description of what was done (e.g., the exact SQL query or command).
- **Intent**: *Why* the agent performed the action.
- **Outcome**: The measurable result or observation following the action.
- **Severity**: The impact level of the outcome (None, Low, Medium, High, Critical).

## Severity Levels

CausalOS uses severity to help agents prioritize which memories to "fear" or respect.

| Level | Description |
| :--- | :--- |
| `NONE` | Standard operation, no negative impact. |
| `LOW` | Minor side effects or cosmetic issues. |
| `MEDIUM` | Performance degradation or non-critical bugs. |
| `HIGH` | Data corruption or partial service outage. |
| `CRITICAL` | Total system failure, large-scale data loss, or security breach. |

## Action Types

Categorizing actions allows for more efficient filtering and specialized guarding.

- `DB_WRITE` / `DB_DELETE`: Database mutations.
- `FILE_OP`: Filesystem modifications.
- `API_CALL`: External service requests.
- `SHELL`: Direct terminal executions.
- `NETWORK`: Routing or firewall changes.
- `OTHER`: Catch-all for generic actions.

## Causal Pools

**Causal Pools** allow multiple agents to share a common memory. By assigning agents to a specific `pool_id`, they can "learn" from each other's mistakes in real-time.

- **Local Memory**: Agent only recalls their own history.
- **Shared Memory**: Agents in the same pool recall the collective history of the pool.

## Downstream Effects

Sometimes an action has a "delayed" impact. An agent might delete a cache (Action), and 10 minutes later, the database CPU spikes (Downstream Effect). CausalOS allows you to append these observations to original records to build a complete causal chain.
