# show_agentaddr.py - Show the AgentAddr for any agent

import json
import sys

def show_agent_addr(agent_name, index_file="index.json"):
    with open(index_file, 'r') as f:
        index = json.load(f)
    
    for agent in index['agents']:
        if agent['agent_name'] == agent_name:
            print(f"\n{'='*60}")
            print(f"AGENTADDR for '{agent_name}'")
            print(f"{'='*60}")
            print(json.dumps(agent, indent=2))
            return agent
    
    print(f"❌ Agent '{agent_name}' not found")
    return None

if __name__ == "__main__":
    agent_name = sys.argv[1] if len(sys.argv) > 1 else "weather.acme.internal"
    show_agent_addr(agent_name)