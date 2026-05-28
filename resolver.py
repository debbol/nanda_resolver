#!/usr/bin/env python3
# resolver.py - NANDA Agent Resolver Service

import json
import base64
import time
import os
import sys
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from typing import Dict, Optional
import requests
from cryptography.hazmat.primitives.asymmetric import ed25519
import base58

class NANDAResolver:
    def __init__(self, index_file="index.json"):
        self.index_file = index_file
        self.cache = {}
        self.load_index()
    
    def load_index(self):
        """Load the NANDA index from file"""
        if not os.path.exists(self.index_file):
            print(f"[Error] Index file '{self.index_file}' not found")
            print(f"       Run 'python generate_keys.py' then 'python create_facts.py' first")
            self.agents = {}
            return
            
        try:
            with open(self.index_file, 'r') as f:
                content = f.read().strip()
                if not content:
                    print(f"[Error] {self.index_file} is empty")
                    self.agents = {}
                    return
                self.index_data = json.loads(content)
            self.agents = {a['agent_name']: a for a in self.index_data['agents']}
            print(f"[Index] Loaded {len(self.agents)} agents")
            for name in self.agents.keys():
                print(f"  - {name}")
        except json.JSONDecodeError as e:
            print(f"[Error] Invalid JSON in {self.index_file}: {e}")
            self.agents = {}
        except Exception as e:
            print(f"[Error] Failed to load index: {e}")
            self.agents = {}
    
    def verify_agent_addr(self, agent_addr: dict) -> bool:
        """Verify Ed25519 signature of AgentAddr record"""
        signature_b64 = agent_addr.get('signature')
        agent_id = agent_addr.get('agent_id')
        
        if not signature_b64 or not agent_id:
            return False
        
        # Create message without signature
        data = {k: v for k, v in agent_addr.items() if k != 'signature'}
        message = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
        
        try:
            signature = base64.b64decode(signature_b64)
        except:
            return False
        
        # Extract public key from did:key
        try:
            if not agent_id.startswith("did:key:"):
                return False
            
            key_part = agent_id.split(":")[2]
            decoded = base58.b58decode(key_part)
            if len(decoded) < 2 or decoded[0] != 0xed:
                return False
            public_key_bytes = decoded[1:]
            
            public_key = ed25519.Ed25519PublicKey.from_public_bytes(public_key_bytes)
            public_key.verify(signature, message)
            return True
        except Exception:
            return False
    
    def verify_agent_facts(self, facts: dict) -> bool:
        """Verify the VC proof in AgentFacts"""
        proof = facts.get('proof')
        if not proof:
            return False
        
        issuer = facts.get('issuer')
        if not issuer:
            return False
        
        proof_value = proof.get('proofValue')
        if not proof_value:
            return False
        
        # Create facts without proof for verification
        facts_without_proof = {k: v for k, v in facts.items() if k != 'proof'}
        canonical = json.dumps(facts_without_proof, sort_keys=True, separators=(',', ':'))
        
        try:
            signature = base58.b58decode(proof_value)
        except:
            return False
        
        # Extract public key from issuer DID
        try:
            if not issuer.startswith("did:key:"):
                return False
            key_part = issuer.split(":")[2]
            decoded = base58.b58decode(key_part)
            if len(decoded) < 2 or decoded[0] != 0xed:
                return False
            public_key_bytes = decoded[1:]
            public_key = ed25519.Ed25519PublicKey.from_public_bytes(public_key_bytes)
            public_key.verify(signature, canonical.encode())
            return True
        except Exception:
            return False
    
    def resolve(self, agent_name: str) -> Optional[dict]:
        print(f"\n{'='*50}")
        print(f"[Resolve] Looking up: {agent_name}")
        print(f"{'='*50}")
        
        if agent_name not in self.agents:
            print(f"  [✗] Agent '{agent_name}' not found")
            return None
        
        agent_addr = self.agents[agent_name]
        print(f"  [✓] Found in index")
        
        # Check cache
        if agent_name in self.cache:
            cached_facts, cached_time = self.cache[agent_name]
            ttl = agent_addr.get('ttl', 300)
            if (time.time() - cached_time) < ttl:
                print(f"  [✓] Returning cached (TTL={ttl}s)")
                return cached_facts
        
        # Verify AgentAddr
        print(f"  [→] Verifying AgentAddr signature...")
        if not self.verify_agent_addr(agent_addr):
            print(f"  [✗] AgentAddr signature invalid!")
            return None
        print(f"  [✓] AgentAddr signature valid")
        
        # Fetch AgentFacts
        facts_url = agent_addr['facts_url']
        print(f"  [→] Fetching from: {facts_url}")
        try:
            response = requests.get(facts_url, timeout=10)
            if response.status_code != 200:
                print(f"  [✗] HTTP {response.status_code}")
                return None
            facts = response.json()
        except Exception as e:
            print(f"  [✗] Failed: {e}")
            return None
        print(f"  [✓] Fetched ({len(json.dumps(facts))} bytes)")
        
        # Verify VC
        print(f"  [→] Verifying VC signature...")
        if not self.verify_agent_facts(facts):
            print(f"  [✗] VC signature invalid!")
            return None
        print(f"  [✓] VC signature valid")
        
        # Cache and return
        self.cache[agent_name] = (facts, time.time())
        subject = facts.get('credentialSubject', {})
        
        print(f"\n  [✓] RESOLUTION COMPLETE")
        print(f"      Agent: {subject.get('agent_name')}")
        print(f"      Capabilities: {', '.join(subject.get('capabilities', []))}")
        
        return subject
    
    def list_agents(self) -> list:
        return list(self.agents.keys())


class ResolverHTTPHandler(BaseHTTPRequestHandler):
    resolver = None
    
    def do_GET(self):
        parsed = urlparse(self.path)
        
        if parsed.path == '/resolve':
            query = parse_qs(parsed.query)
            agent_name = query.get('name', [None])[0]
            
            if not agent_name:
                self.send_json(400, {"error": "Missing 'name' parameter"})
                return
            
            result = self.resolver.resolve(agent_name)
            if result:
                self.send_json(200, {"status": "resolved", "agent": result})
            else:
                self.send_json(404, {"status": "not_found", "agent_name": agent_name})
        
        elif parsed.path == '/list':
            agents = self.resolver.list_agents()
            self.send_json(200, {"agents": agents})
        
        elif parsed.path == '/health':
            self.send_json(200, {"status": "healthy", "agents_loaded": len(self.resolver.agents)})
        
        elif parsed.path == '/':
            self.send_html()
        else:
            self.send_json(404, {"error": "Not found"})
    
    def send_json(self, status, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())
    
    def send_html(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html')
        self.end_headers()
        html = """<html><head><title>NANDA Resolver</title></head>
        <body><h1>🔍 NANDA Agent Resolver</h1>
        <p>W3C-compliant Agent Resolution System</p>
        <h2>Endpoints:</h2>
        <ul>
            <li><a href="/list">GET /list</a> - List agents</li>
            <li><a href="/resolve?name=weather.acme.internal">GET /resolve?name=weather.acme.internal</a></li>
            <li><a href="/health">GET /health</a></li>
        </ul>
        </body></html>"""
        self.wfile.write(html.encode())
    
    def log_message(self, format, *args):
        print(f"[HTTP] {args[0]}")


def start_facts_server():
    """HTTP server for agent facts files"""
    import http.server
    import socketserver
    PORT = 8081
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"\n📁 AgentFacts server on http://localhost:{PORT}")
        print(f"   Serving: weather.json, translate.json, email.json")
        httpd.serve_forever()


def main():
    if len(sys.argv) < 2:
        print("""
NANDA Agent Resolver
====================

Usage:
    python generate_keys.py           - Generate keys and index (FIRST)
    python create_facts.py            - Create signed AgentFacts (SECOND)
    python resolver.py serve          - Start resolver server (THIRD)
    python resolver.py list           - List registered agents
    python resolver.py resolve <name> - Resolve an agent

Example:
    python generate_keys.py
    python create_facts.py
    python resolver.py serve
    # In another terminal:
    python resolver.py list
    python resolver.py resolve weather.acme.internal
        """)
        return
    
    cmd = sys.argv[1]
    
    if cmd == "serve":
        if not os.path.exists("index.json"):
            print("\n❌ index.json not found. Run 'python generate_keys.py' first.\n")
            return
        
        # Start facts server
        facts_thread = threading.Thread(target=start_facts_server, daemon=True)
        facts_thread.start()
        time.sleep(1)
        
        # Start resolver
        ResolverHTTPHandler.resolver = NANDAResolver()
        port = 8080
        server = HTTPServer(('localhost', port), ResolverHTTPHandler)
        print(f"\n🚀 Resolver on http://localhost:{port}")
        print("   GET /list, GET /resolve?name=<name>, GET /health")
        print("\nPress Ctrl+C to stop\n")
        
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down...")
            server.shutdown()
    
    elif cmd == "list":
        resolver = NANDAResolver()
        agents = resolver.list_agents()
        if agents:
            print("\n📋 Registered agents:")
            for a in agents:
                print(f"   • {a}")
        else:
            print("\n❌ No agents found.\n")
    
    elif cmd == "resolve":
        if len(sys.argv) < 3:
            print("Usage: python resolver.py resolve <agent_name>")
            return
        resolver = NANDAResolver()
        resolver.resolve(sys.argv[2])
    
    else:
        print(f"Unknown: {cmd}")


if __name__ == "__main__":
    main()