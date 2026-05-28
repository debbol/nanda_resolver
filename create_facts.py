#!/usr/bin/env python3
# create_facts.py - Create signed Verifiable Credentials for each agent

import json
import base64
import time
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
import base58

def create_vc_facts(agent_name: str, issuer_did: str, private_key, 
                    capabilities: list, endpoints: list, owner: str) -> dict:
    """Create a signed Verifiable Credential for agent facts"""
    
    vc = {
        "@context": ["https://www.w3.org/2018/credentials/v1"],
        "id": f"urn:uuid:{agent_name.replace('.', '_')}",
        "type": ["VerifiableCredential", "NANDAgentFacts"],
        "issuer": issuer_did,
        "issuanceDate": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "validUntil": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() + 86400)),
        "credentialSubject": {
            "agent_name": agent_name,
            "capabilities": capabilities,
            "endpoints": endpoints,
            "owner": owner
        }
    }
    
    # Create canonical form without proof
    canonical = json.dumps(vc, sort_keys=True, separators=(',', ':'))
    
    # Sign
    signature = private_key.sign(canonical.encode())
    signature_b58 = base58.b58encode(signature).decode()
    
    # Add proof
    vc["proof"] = {
        "type": "DataIntegrityProof",
        "cryptosuite": "eddsa-2022",
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "verificationMethod": f"{issuer_did}#key-1",
        "proofPurpose": "assertionMethod",
        "proofValue": signature_b58
    }
    
    return vc

# Load the private keys
print("Loading private keys...")
with open("private_keys.json", "r") as f:
    keys_data = json.load(f)

# Reconstruct private keys
weather_priv_bytes = base64.b64decode(keys_data["weather"])
translate_priv_bytes = base64.b64decode(keys_data["translate"])
email_priv_bytes = base64.b64decode(keys_data["email"])

weather_priv = ed25519.Ed25519PrivateKey.from_private_bytes(weather_priv_bytes)
translate_priv = ed25519.Ed25519PrivateKey.from_private_bytes(translate_priv_bytes)
email_priv = ed25519.Ed25519PrivateKey.from_private_bytes(email_priv_bytes)

# Load the index to get DIDs
with open("index.json", "r") as f:
    index = json.load(f)

print("Creating signed AgentFacts...")

# Create facts for weather agent
weather_facts = create_vc_facts(
    agent_name="weather.acme.internal",
    issuer_did=index["agents"][0]["agent_id"],
    private_key=weather_priv,
    capabilities=["get_current_weather", "forecast_7day", "weather_alerts"],
    endpoints=[
        {"priority": 1, "url": "https://api.weather.gov/v1/current", "protocol": "REST", "region": "us-east"},
        {"priority": 2, "url": "https://api.weather-backup.com/v1/current", "protocol": "REST", "region": "eu-west"}
    ],
    owner="acme_weather_dept"
)

# Create facts for translate agent
translate_facts = create_vc_facts(
    agent_name="translate.global",
    issuer_did=index["agents"][1]["agent_id"],
    private_key=translate_priv,
    capabilities=["translate_text", "detect_language", "batch_translate"],
    endpoints=[
        {"priority": 1, "url": "https://api.translate.com/v2/translate", "protocol": "gRPC", "region": "global"}
    ],
    owner="acme_translation"
)

# Create facts for email agent
email_facts = create_vc_facts(
    agent_name="email.nanda.internal",
    issuer_did=index["agents"][2]["agent_id"],
    private_key=email_priv,
    capabilities=["send_email", "check_status", "get_quota"],
    endpoints=[
        {"priority": 1, "url": "https://email-api.acme.com/v1/send", "protocol": "REST", "region": "us-east"}
    ],
    owner="acme_email_services"
)

# Save fact files
with open("weather.json", "w") as f:
    json.dump(weather_facts, f, indent=2)

with open("translate.json", "w") as f:
    json.dump(translate_facts, f, indent=2)

with open("email.json", "w") as f:
    json.dump(email_facts, f, indent=2)

print("✅ Created signed AgentFacts files:")
print("   - weather.json")
print("   - translate.json")
print("   - email.json")
print("\n✅ Setup complete! Run: python resolver.py serve")