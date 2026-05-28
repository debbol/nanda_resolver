# index_to_agentaddr.py - Complete working example

import json
from typing import Optional, Dict

class IndexToAgentAddrResolver:
    """Resolves agent names to AgentAddr records from the index"""
    
    def __init__(self, index_file: str = "index.json"):
        """Load the index file"""
        with open(index_file, 'r') as f:
            self.index_data = json.load(f)
        
        # Build the lookup map: agent_name → AgentAddr
        self.agent_map: Dict[str, dict] = {}
        for agent in self.index_data['agents']:
            self.agent_map[agent['agent_name']] = agent
        
        print(f"📚 Loaded {len(self.agent_map)} agents from index")
    
    def resolve(self, agent_name: str) -> Optional[dict]:
        """
        RESOLVE: Index → AgentAddr
        Input: agent_name like "weather.acme.internal"
        Output: AgentAddr record (dict)
        """
        print(f"\n🔍 Resolving: {agent_name}")
        
        # THE RESOLUTION - dictionary lookup by name
        agent_addr = self.agent_map.get(agent_name)
        
        if agent_addr:
            print(f"   ✅ Found AgentAddr")
            print(f"   📋 Agent ID: {agent_addr['agent_id'][:50]}...")
            print(f"   📋 Facts URL: {agent_addr['facts_url']}")
            return agent_addr
        else:
            print(f"   ❌ Agent '{agent_name}' not found in index")
            print(f"   Available agents: {list(self.agent_map.keys())}")
            return None
    
    def list_all(self) -> list:
        """List all available agent names"""
        return list(self.agent_map.keys())


# Demonstration
if __name__ == "__main__":
    print("="*60)
    print("INDEX → AGENTADDR RESOLUTION")
    print("="*60)
    
    # Create resolver
    resolver = IndexToAgentAddrResolver("index.json")
    
    # Show available agents
    print(f"\n📋 Available agents in index:")
    for name in resolver.list_all():
        print(f"   • {name}")
    
    # Resolve each agent
    test_agents = ["weather.acme.internal", "translate.global", "email.nanda.internal", "unknown.agent"]
    
    for agent_name in test_agents:
        result = resolver.resolve(agent_name)
        if result:
            print(f"\n   ✓ Successfully resolved '{agent_name}' to AgentAddr")
            print(f"     → Next: Fetch AgentFacts from {result['facts_url']}")
        print("-" * 50)