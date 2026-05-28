#!/usr/bin/env python3
# generate_keys.py - Generate real keys and AgentAddr records

import json
import base64
import time
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, PrivateFormat, NoEncryption
import base58

def generate_did_key():
    """Generate a proper did:key from Ed25519 keypair"""
    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    
    # Get public key bytes
    public_bytes = public_key.public_bytes(
        encoding=Encoding.Raw,
        format=PublicFormat.Raw
    )
    
    # Create multicodec with Ed25519 marker (0xed)
    multicodec_ed25519 = bytes([0xed])
    full_key_bytes = multicodec_ed25519 + public_bytes
    
    # Encode as base58 (did:key format)
    did_key = f"did:key:{base58.b58encode(full_key_bytes).decode()}"
    
    return private_key, public_key, did_key

def sign_message(private_key, message: dict) -> str:
    """Sign a JSON message with Ed25519"""
    # Canonicalize JSON (sorted keys, no spaces)
    message_json = json.dumps(message, sort_keys=True, separators=(',', ':'))
    signature = private_key.sign(message_json.encode())
    return base64.b64encode(signature).decode()

def create_agent_addr(agent_name: str, agent_id: str, facts_url: str, 
                      resolver_url: str, ttl: int, private_key) -> dict:
    """Create a signed AgentAddr record"""
    # Create the record without signature
    record = {
        "agent_name": agent_name,
        "agent_id": agent_id,
        "facts_url": facts_url,
        "resolver_url": resolver_url,
        "ttl": ttl
    }
    
    # Sign it
    signature = sign_message(private_key, record)
    
    # Add signature (public key is embedded in agent_id as did:key)
    record["signature"] = signature
    
    return record

# Generate three agents
print("Generating keys and AgentAddr records...")
print("="*60)

# Agent 1: Weather Service
priv1, pub1, did1 = generate_did_key()
print(f"\n1. Weather Agent")
print(f"   DID: {did1}")

addr1 = create_agent_addr(
    agent_name="weather.acme.internal",
    agent_id=did1,
    facts_url="http://localhost:8081/weather.json",
    resolver_url="http://localhost:8080/resolve",
    ttl=300,
    private_key=priv1
)

# Agent 2: Translation Service
priv2, pub2, did2 = generate_did_key()
print(f"\n2. Translation Agent")
print(f"   DID: {did2}")

addr2 = create_agent_addr(
    agent_name="translate.global",
    agent_id=did2,
    facts_url="http://localhost:8081/translate.json",
    resolver_url="http://localhost:8080/resolve",
    ttl=600,
    private_key=priv2
)

# Agent 3: Email Service
priv3, pub3, did3 = generate_did_key()
print(f"\n3. Email Agent")
print(f"   DID: {did3}")

addr3 = create_agent_addr(
    agent_name="email.nanda.internal",
    agent_id=did3,
    facts_url="http://localhost:8081/email.json",
    resolver_url="http://localhost:8080/resolve",
    ttl=3600,
    private_key=priv3
)

# Create the index file
index = {
    "index_name": "nanda_agent_index",
    "version": "1.0",
    "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "agents": [addr1, addr2, addr3]
}

# Save index.json
with open("index.json", "w") as f:
    json.dump(index, f, indent=2)

print("\n" + "="*60)
print("✅ index.json created with real signatures!")

# Save the private keys for later use
private_keys_storage = {}
for i, (name, priv) in enumerate([("weather", priv1), ("translate", priv2), ("email", priv3)]):
    private_bytes = priv.private_bytes(
        encoding=Encoding.Raw,
        format=PrivateFormat.Raw,
        encryption_algorithm=NoEncryption()
    )
    private_keys_storage[name] = base64.b64encode(private_bytes).decode()

with open("private_keys.json", "w") as f:
    json.dump(private_keys_storage, f, indent=2)

print("✅ private_keys.json created")
print("\nNext step: Run 'python create_facts.py' to generate AgentFacts")