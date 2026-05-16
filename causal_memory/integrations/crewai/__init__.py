try:
    from crewai import Agent, Crew, Task, Process
    from crewai.tools import BaseTool
    from crewai.memory import Context
except ImportError:
    raise ImportError(
        "Could not import crewai. Please install it with "
        "`pip install causal-os[crewai]` to use this integration."
    )

from typing import Any, Dict, List, Optional
from ... import CausalMemory
from ...models import ActionType, Severity


class CausalMemoryContext(Context):
    """
    CrewAI context wrapper that records agent actions and outcomes 
    into CausalMemory.
    """
    def __init__(self, memory: CausalMemory):
        self.memory = memory
        super().__init__()

    def add_agent_message(self, agent: Agent, message: str) -> None:
        """Record agent messages as causal events"""
        self.memory.record(
            action_type=ActionType.OTHER,
            action_detail=f"agent:{agent.role}",
            outcome=message,
            severity=Severity.NONE,
            tags=["crewai", "agent_message"]
        )
        super().add_agent_message(agent, message)

    def add_task_result(self, task: Task, result: str) -> None:
        """Record task results as causal events"""
        self.memory.record(
            action_type=ActionType.TASK_COMPLETION,
            action_detail=f"task:{task.description}",
            outcome=result,
            severity=Severity.NONE,
            tags=["crewai", "task_result"]
        )
        super().add_task_result(task, result)


class CausalMemoryCrew(Crew):
    """
    CrewAI crew wrapper that integrates CausalMemory for tracking agent interactions
    and decision-making processes.
    """
    def __init__(self, memory: CausalMemory, *args, **kwargs):
        self.memory = memory
        super().__init__(*args, **kwargs)

    def kickoff(self, *args, **kwargs) -> str:
        """Record crew kickoff as a causal event"""
        self.memory.record(
            action_type=ActionType.TASK_COMPLETION,
            action_detail="crew_kickoff",
            outcome=f"Crew initiated with {len(self.agents)} agents",
            severity=Severity.NONE,
            tags=["crewai", "kickoff"]
        )
        
        result = super().kickoff(*args, **kwargs)
        
        # Record final result
        self.memory.record(
            action_type=ActionType.TASK_COMPLETION,
            action_detail="crew_completion",
            outcome=result,
            severity=Severity.NONE,
            tags=["crewai", "completion"]
        )
        
        return result


class CausalTool(BaseTool):
    """
    CrewAI tool wrapper that records tool usage in CausalMemory.
    """
    def __init__(self, memory: CausalMemory, tool: BaseTool):
        self.memory = memory
        self.tool = tool
        super().__init__(
            name=tool.name,
            description=tool.description,
            args=tool.args
        )

    def _run(self, **kwargs) -> str:
        """Run the tool and record the execution"""
        try:
            result = self.tool._run(**kwargs)
            
            self.memory.record(
                action_type=ActionType.API_CALL,
                action_detail=f"tool:{self.name}",
                outcome=result,
                severity=Severity.NONE,
                tags=["crewai", "tool_usage"]
            )
            
            return result
        except Exception as e:
            self.memory.record(
                action_type=ActionType.ERROR,
                action_detail=f"tool:{self.name}",
                outcome=f"Tool execution failed: {str(e)}",
                severity=Severity.HIGH,
                tags=["crewai", "tool_error"]
            )
            raise

    def _arun(self, **kwargs) -> str:
        """Run the tool asynchronously and record the execution"""
        try:
            result = self.tool._arun(**kwargs)
            
            self.memory.record(
                action_type=ActionType.API_CALL,
                action_detail=f"tool:{self.name}",
                outcome=result,
                severity=Severity.NONE,
                tags=["crewai", "tool_usage"]
            )
            
            return result
        except Exception as e:
            self.memory.record(
                action_type=ActionType.ERROR,
                action_detail=f"tool:{self.name}",
                outcome=f"Tool execution failed: {str(e)}",
                severity=Severity.HIGH,
                tags=["crewai", "tool_error"]
            )
            raise


def wrap_crewai_memory(memory: CausalMemory) -> CausalMemoryContext:
    """
    Wrap CrewAI memory with CausalMemory integration.
    """
    return CausalMemoryContext(memory)


def wrap_crewai_crew(memory: CausalMemory, crew: Crew) -> CausalMemoryCrew:
    """
    Wrap CrewAI crew with CausalMemory integration.
    """
    return CausalMemoryCrew(memory, agents=crew.agents, tasks=crew.tasks, process=crew.process)


def wrap_crewai_tool(memory: CausalMemory, tool: BaseTool) -> CausalTool:
    """
    Wrap CrewAI tool with CausalMemory integration.
    """
    return CausalTool(memory, tool)