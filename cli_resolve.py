# cli_resolve.py - Simple CLI for index resolution

import json
import sys

def resolve_agent(agent_name, index_file="index.json"):
    """Resolve agent_name to AgentAddr"""
    with open(index_file, 'r') as f:
        index = json.load(f)
    
    for agent in index['agents']:
        if agent['agent_name'] == agent_name:
            return agent
    return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cli_resolve.py <agent_name>")
        print("Example: python cli_resolve.py weather.acme.internal")
        sys.exit(1)
    
    agent_name = sys.argv[1]
    result = resolve_agent(agent_name)
    
    if result:
        print(f"\n✅ AgentAddr for '{agent_name}':")
        print(json.dumps(result, indent=2))
    else:
        print(f"\n❌ Agent '{agent_name}' not found in index")