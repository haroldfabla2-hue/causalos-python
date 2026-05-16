"""
Example usage of CausalMemory with CrewAI integration.

This example demonstrates how to integrate CausalMemory with CrewAI
to track agent actions, decisions, and outcomes.
"""

from causal_memory import CausalMemory
from causal_memory.integrations.crewai import wrap_crewai_memory, wrap_crewai_crew
from crewai import Agent, Crew, Task, Process
from crewai.tools import BaseTool

# Initialize CausalMemory
memory = CausalMemory()

# Wrap CrewAI memory with CausalMemory integration
crewai_memory = wrap_crewai_memory(memory)

# Example tool
class SearchTool(BaseTool):
    name = "Search"
    description = "Search for information"
    args = {"query": {"type": "string", "description": "Search query"}}

    def _run(self, query: str) -> str:
        return f"Search results for: {query}"

# Create agents
researcher = Agent(
    role='Researcher',
    goal='Research topics thoroughly',
    backstory='You are an expert researcher',
    tools=[SearchTool()]
)

writer = Agent(
    role='Writer',
    goal='Write compelling content',
    backstory='You are a professional writer',
    tools=[]
)

# Create tasks
research_task = Task(
    description='Research AI agents',
    agent=researcher
)

write_task = Task(
    description='Write about AI agents',
    agent=writer
)

# Create crew with CausalMemory integration
crew = wrap_crewai_crew(memory, Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential
))

# Execute the crew
if __name__ == "__main__":
    result = crew.kickoff()
    print(f"Crew result: {result}")
    
    # View recorded causal memories
    print("\nCausal Memory Records:")
    for record in memory.get_records():
        print(f"- {record.action_type}: {record.action_detail} -> {record.outcome}")