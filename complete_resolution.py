# complete_resolution.py - Full NANDA resolution flow

import json
import base64
import requests
from cryptography.hazmat.primitives.asymmetric import ed25519
import base58

class NANDAResolver:
    def __init__(self, index_file="index.json"):
        with open(index_file, 'r') as f:
            self.index = json.load(f)
        self.agents = {a['agent_name']: a for a in self.index['agents']}
    
    def resolve_agent_addr(self, agent_name):
        """STEP 1: Index → AgentAddr"""
        if agent_name not in self.agents:
            return None
        return self.agents[agent_name]
    
    def verify_agent_addr(self, agent_addr):
        """Verify AgentAddr signature"""
        data = {k: v for k, v in agent_addr.items() if k != 'signature'}
        message = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
        
        signature = base64.b64decode(agent_addr['signature'])
        key_part = agent_addr['agent_id'].split(":")[2]
        public_key_bytes = base58.b58decode(key_part)[1:]
        public_key = ed25519.Ed25519PublicKey.from_public_bytes(public_key_bytes)
        
        public_key.verify(signature, message)
        return True
    
    def fetch_agent_facts(self, agent_addr):
        """STEP 2: AgentAddr → AgentFacts"""
        response = requests.get(agent_addr['facts_url'])
        return response.json()
    
    def resolve_full(self, agent_name):
        """Complete: Name → Index → AgentAddr → AgentFacts"""
        print(f"\n🔍 Resolving: {agent_name}")
        
        # Step 1: Index lookup
        agent_addr = self.resolve_agent_addr(agent_name)
        if not agent_addr:
            return None
        print(f"  ✓ Found AgentAddr")
        
        # Step 2: Verify
        self.verify_agent_addr(agent_addr)
        print(f"  ✓ Signature verified")
        
        # Step 3: Fetch facts
        facts = self.fetch_agent_facts(agent_addr)
        print(f"  ✓ AgentFacts fetched")
        
        return facts

# Run it
resolver = NANDAResolver()
result = resolver.resolve_full("weather.acme.internal")
if result:
    print(f"\n✅ Full resolution complete!")
    print(f"   Agent: {result['credentialSubject']['agent_name']}")
    print(f"   Capabilities: {result['credentialSubject']['capabilities']}")