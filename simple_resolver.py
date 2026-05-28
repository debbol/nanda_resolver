#!/usr/bin/env python3
"""
Simple NANDA Index Resolver
Shows how to resolve AgentName → AgentAddr from the index
"""

import json
import base64
from cryptography.hazmat.primitives.asymmetric import ed25519
import base58

class SimpleResolver:
    def __init__(self, index_file="index.json"):
        """Load the index file"""
        with open(index_file, 'r') as f:
            self.index = json.load(f)
        
        # Create lookup map: agent_name -> AgentAddr
        self.agents = {}
        for agent in self.index['agents']:
            self.agents[agent['agent_name']] = agent
        
        print(f"Loaded {len(self.agents)} agents into index")
    
    def resolve_agent_addr(self, agent_name: str) -> dict:
        """
        Step 1: Resolve agent_name to AgentAddr
        This is the INDEX → AGENTADDR resolution
        """
        print(f"\n{'='*50}")
        print(f"RESOLVING: {agent_name}")
        print(f"{'='*50}")
        
        # Step 1a: Look up in index
        if agent_name not in self.agents:
            print(f"❌ Agent '{agent_name}' not found in index")
            return None
        
        agent_addr = self.agents[agent_name]
        
        print(f"✅ Found AgentAddr in index")
        print(f"\n📋 AGENTADDR RECORD:")
        print(f"   agent_name: {agent_addr['agent_name']}")
        print(f"   agent_id:   {agent_addr['agent_id'][:50]}...")
        print(f"   facts_url:  {agent_addr['facts_url']}")
        print(f"   resolver_url: {agent_addr['resolver_url']}")
        print(f"   ttl:        {agent_addr['ttl']} seconds")
        print(f"   signature:  {agent_addr['signature'][:40]}...")
        
        return agent_addr
    
    def verify_agent_addr(self, agent_addr: dict) -> bool:
        """
        Verify the AgentAddr signature to ensure it hasn't been tampered
        """
        print(f"\n🔍 VERIFYING AGENTADDR SIGNATURE:")
        
        signature_b64 = agent_addr.get('signature')
        agent_id = agent_addr.get('agent_id')
        
        if not signature_b64 or not agent_id:
            print("   ❌ Missing signature or agent_id")
            return False
        
        # Recreate the message that was signed (without signature field)
        data_to_verify = {
            "agent_name": agent_addr['agent_name'],
            "agent_id": agent_addr['agent_id'],
            "facts_url": agent_addr['facts_url'],
            "resolver_url": agent_addr['resolver_url'],
            "ttl": agent_addr['ttl']
        }
        message = json.dumps(data_to_verify, sort_keys=True, separators=(',', ':')).encode()
        
        # Decode signature
        try:
            signature = base64.b64decode(signature_b64)
            print(f"   ✓ Signature decoded ({len(signature)} bytes)")
        except:
            print("   ❌ Failed to decode signature")
            return False
        
        # Extract public key from did:key
        try:
            # agent_id is a did:key like "did:key:z6MkhaXgBZDvotDkL5257f..."
            key_part = agent_id.split(":")[2]
            decoded = base58.b58decode(key_part)
            
            # First byte (0xed) is multicodec for Ed25519
            if decoded[0] != 0xed:
                print(f"   ❌ Invalid key type: {hex(decoded[0])}")
                return False
            
            public_key_bytes = decoded[1:]  # Remove the 0xed prefix
            public_key = ed25519.Ed25519PublicKey.from_public_bytes(public_key_bytes)
            print(f"   ✓ Public key extracted from DID")
            
            # Verify the signature
            public_key.verify(signature, message)
            print(f"   ✅ SIGNATURE VALID - AgentAddr is authentic")
            return True
            
        except Exception as e:
            print(f"   ❌ Verification failed: {e}")
            return False


# Alternative: Direct dictionary lookup (fastest)
def resolve_by_name_simple(index_file="index.json", agent_name="weather.acme.internal"):
    """The simplest possible index lookup"""
    with open(index_file, 'r') as f:
        index = json.load(f)
    
    # Linear search through agents
    for agent in index['agents']:
        if agent['agent_name'] == agent_name:
            return agent
    
    return None


# Demonstration
if __name__ == "__main__":
    print("="*60)
    print("NANDA INDEX → AGENTADDR RESOLUTION")
    print("="*60)
    
    # Create resolver
    resolver = SimpleResolver("index.json")
    
    # Example 1: Resolve weather agent
    print("\n" + "─"*50)
    print("EXAMPLE 1: Resolve 'weather.acme.internal'")
    print("─"*50)
    
    agent_addr = resolver.resolve_agent_addr("weather.acme.internal")
    
    if agent_addr:
        # Verify the signature
        resolver.verify_agent_addr(agent_addr)
        
        print(f"\n✅ RESOLUTION SUCCESSFUL!")
        print(f"   Next step: Fetch AgentFacts from {agent_addr['facts_url']}")
    
    # Example 2: Resolve translate agent
    print("\n" + "─"*50)
    print("EXAMPLE 2: Resolve 'translate.global'")
    print("─"*50)
    
    agent_addr2 = resolver.resolve_agent_addr("translate.global")
    
    if agent_addr2:
        resolver.verify_agent_addr(agent_addr2)
    
    # Example 3: Using simple function
    print("\n" + "─"*50)
    print("EXAMPLE 3: Simple dictionary lookup")
    print("─"*50)
    
    result = resolve_by_name_simple("index.json", "email.nanda.internal")
    if result:
        print(f"✅ Found: {result['agent_name']} → {result['agent_id'][:40]}...")
    
    # Example 4: Show the data flow
    print("\n" + "="*60)
    print("DATA FLOW SUMMARY")
    print("="*60)
    print("""
    Client Request: "resolve weather.acme.internal"
                        ↓
    ┌─────────────────────────────────────────────────────────┐
    │  STEP 1: Lookup in index.json                           │
    │                                                          │
    │  index.json contains:                                    │
    │  {                                                       │
    │    "agents": [                                           │
    │      {                                                   │
    │        "agent_name": "weather.acme.internal",  ←──── Match│
    │        "agent_id": "did:key:z6Mk...",                   │
    │        "facts_url": "http://localhost:8081/weather.json",│
    │        "signature": "base64..."                          │
    │      }                                                   │
    │    ]                                                     │
    │  }                                                       │
    └─────────────────────────────────────────────────────────┘
                        ↓
    ┌─────────────────────────────────────────────────────────┐
    │  STEP 2: Return AgentAddr record                        │
    │                                                          │
    │  AgentAddr = {                                           │
    │    "agent_name": "weather.acme.internal",               │
    │    "agent_id": "did:key:z6MkhaXgBZDvotDkL5257...",      │
    │    "facts_url": "http://localhost:8081/weather.json",   │
    │    "resolver_url": "http://localhost:8080/resolve",     │
    │    "ttl": 300,                                          │
    │    "signature": "5jHkL9zXcVbNmAqW5eRtyU..."              │
    │  }                                                       │
    └─────────────────────────────────────────────────────────┘
                        ↓
    ┌─────────────────────────────────────────────────────────┐
    │  STEP 3: Verify signature (optional but recommended)    │
    │                                                          │
    │  Client can verify that the AgentAddr hasn't been       │
    │  tampered by checking the Ed25519 signature against     │
    │  the public key embedded in agent_id (did:key)          │
    └─────────────────────────────────────────────────────────┘
    """)