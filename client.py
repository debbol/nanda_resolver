# client.py - NANDA Client Tool
# Run: python client.py resolve weather.acme.internal

import json
import sys
import requests
import argparse

class NANDAClient:
    def __init__(self, resolver_url="http://localhost:8080"):
        self.resolver_url = resolver_url
    
    def resolve(self, agent_name: str) -> dict:
        """Resolve an agent via the resolver service"""
        url = f"{self.resolver_url}/resolve?name={agent_name}"
        
        print(f"[Client] Resolving '{agent_name}'...")
        
        try:
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'resolved':
                    agent = data.get('agent', {})
                    print("\n✅ Resolution successful!")
                    return agent
                else:
                    print(f"❌ Resolution failed: {data}")
                    return None
            elif response.status_code == 404:
                print(f"❌ Agent '{agent_name}' not found")
                return None
            else:
                print(f"❌ Error: HTTP {response.status_code}")
                return None
                
        except requests.exceptions.ConnectionError:
            print(f"❌ Cannot connect to resolver at {self.resolver_url}")
            print("   Make sure the resolver is running: python resolver.py serve")
            return None
    
    def list_agents(self) -> list:
        """List all available agents"""
        url = f"{self.resolver_url}/list"
        
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json().get('agents', [])
        except:
            pass
        return []


def main():
    parser = argparse.ArgumentParser(description='NANDA Agent Client')
    parser.add_argument('command', choices=['list', 'resolve'], 
                       help='Command to execute')
    parser.add_argument('agent_name', nargs='?', 
                       help='Agent name to resolve (required for resolve)')
    parser.add_argument('--resolver', default='http://localhost:8080',
                       help='Resolver service URL')
    
    args = parser.parse_args()
    
    client = NANDAClient(args.resolver)
    
    if args.command == 'list':
        agents = client.list_agents()
        print("\n📋 Registered agents:")
        for agent in agents:
            print(f"   • {agent}")
        print()
    
    elif args.command == 'resolve':
        if not args.agent_name:
            print("Error: agent_name required for resolve command")
            sys.exit(1)
        
        result = client.resolve(args.agent_name)
        
        if result:
            print("\n" + "="*60)
            print("AGENT DETAILS")
            print("="*60)
            print(f"Name:          {result.get('agent_name')}")
            print(f"Capabilities:  {', '.join(result.get('capabilities', []))}")
            print(f"Owner:         {result.get('owner')}")
            print("\nEndpoints:")
            for ep in result.get('endpoints', []):
                print(f"  • {ep.get('url')} (priority: {ep.get('priority')}, protocol: {ep.get('protocol')})")
            print()
        else:
            sys.exit(1)


if __name__ == "__main__":
    main()