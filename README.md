# Nanda Resolver - Decentralized Agent Identity & Resolution System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## Overview

Nanda Resolver implements a decentralized agent identity and routing system based on the AgentAddr architecture. It provides cryptographic identity verification, dynamic endpoint resolution, and real-time credential revocation checking.

### Architecture Features

- **Decentralized Identifiers (DIDs)** - Self-sovereign identity without central authorities
- **AgentAddr Records** - Cryptographic identity with TTL-based routing
- **Facts Layer** - Verifiable credentials with <1 second revocation
- **Dynamic Resolution** - Geo-load balanced endpoints with rotating addresses
- **Privacy Protection** - IPFS/Tor/CDN backed private data storage

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/debbol/nanda_resolver.git
cd nanda_resolver
2. Create virtual environment (recommended)
bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
3. Install dependencies
bash
pip install -r requirements.txt
If requirements.txt doesn't exist, install manually:

bash
pip install cryptography flask requests
Project Structure
text
nanda_resolver/
├── resolver.py              # Core resolver implementation
├── simple_resolver.py       # Simplified resolver for testing
├── client.py                # Client interface for resolution
├── complete_resolution.py   # Full resolution workflow
├── api_resolver.py          # REST API endpoint
├── cli_resolve.py           # Command-line interface
├── generate_keys.py         # Key pair generation
├── create_facts.py          # Create agent facts/credentials
├── index_to_agentaddr.py    # Convert index to AgentAddr
├── show_agentaddr.py        # Display AgentAddr information
├── index.json               # Example index data
├── email.json               # Example email fact
├── weather.json             # Example weather fact
├── translate.json           # Example translation fact
└── README.md
Quick Start
1. Generate cryptographic keys
bash
python generate_keys.py
This creates:

public_key.pem - Your public key

private_key.pem - Your private key (keep secure!)

2. Create an Agent Identity
bash
python create_facts.py
Follow the prompts to create your agent facts and generate an AgentAddr.

3. Run the resolver server
bash
python api_resolver.py
The resolver will start on http://localhost:8000

4. Resolve an AgentAddr
Using CLI:

bash
python cli_resolve.py --did "did:example:123"
Using Python:

python
from client import ResolverClient

client = ResolverClient("http://localhost:8000")
result = client.resolve("did:example:123")
print(result)
Usage Examples
Complete Resolution Workflow
bash
python complete_resolution.py --agentaddr path/to/agentaddr.json
Show AgentAddr Details
bash
python show_agentaddr.py --file agentaddr_output.json
Convert Index to AgentAddr
bash
python index_to_agentaddr.py --index index.json --output my_agent.json
API Endpoints
When running api_resolver.py:

Endpoint	Method	Description
/resolve/{did}	GET	Resolve a DID to AgentAddr
/facts/{did}	GET	Get agent facts
/status/{did}	GET	Check credential status
/health	GET	Health check
Configuration
Environment Variables
bash
export RESOLVER_HOST="0.0.0.0"
export RESOLVER_PORT=8000
export FACTS_TTL=3600
export ADAPTIVE_RESOLVER_URL="https://your-resolver.com"
TTL Settings
Static endpoints: 1-6 hours

Rotating endpoints: 5-15 minutes

Facts cache: Configurable per agent

Security Best Practices
NEVER commit private_keys.json or *.pem files to git

Use environment variables for sensitive configuration

Rotate endpoints frequently (5-15 minutes recommended)

Enable DDoS protection for production resolvers

Use HTTPS in production

Testing
Manual testing example:

bash
# Generate test keys
python generate_keys.py

# Create test agent
python create_facts.py

# Resolve test agent
python cli_resolve.py --did "did:test:agent001"
Troubleshooting
Module not found errors

bash
pip install cryptography flask requests
Address already in use

bash
export RESOLVER_PORT=8001 && python api_resolver.py
Keys not loading
Ensure keys are in PEM format and paths are correct.

License
This project is licensed under the MIT License - see the LICENSE file for details.

Architecture
text
AgentAddr (DID, ttl, facts_url, private_facts_url, adaptive_resolver_url, signature)
    ↓
Cryptographic Identity & Routing
    ↓
AgentFacts Layer (VC Status List - <1 sec revocation)
    ├── PrimaryFactsURL (agent-hosted)
    └── PrivateFactsURL (IPFS/Tor/CDN)
    ↓
Dynamic Resolution Layer
    ├── Static Endpoint (ttl 1-6 hours)
    ├── Adaptive Resolver (geo-LB/DDoS protection)
    └── Rotating Endpoint (ttl 5-15 minutes)
Acknowledgments
Based on DID and SSI (Self-Sovereign Identity) principles

Implements W3C DID Core specification concepts

Inspired by decentralized agent frameworks

Note: This is a reference implementation. For production use, add proper authentication, rate limiting, and HTTPS termination.

text

## Steps to save and push this README:

### 1. Save the README to your local machine

```bash
cd /home/debbol/nanda_resolver

# Create/overwrite README.md with the content above
cat > README.md << 'EOF'
[PASTE THE ENTIRE README CONTENT ABOVE HERE]
EOF
Or use a text editor:

bash
nano README.md
# Copy-paste the content, then Ctrl+X, Y, Enter
2. Check current git status
bash
git status
3. Add the README file
bash
git add README.md
4. Commit the changes
bash
git commit -m "Add comprehensive README documentation"
5. Push to GitHub
bash
git push origin main
Complete one-line commands to do everything:
If you want to do it all at once:

bash
cd /home/debbol/nanda_resolver && \
git add README.md && \
git commit -m "Add comprehensive README documentation" && \
git push origin main
Verify the push:
bash
# Check that README was uploaded
git log --oneline -1

# Or visit in browser
echo "https://github.com/debbol/nanda_resolver/blob/main/README.md"
Optional: Create a LICENSE file too
bash
cat > LICENSE << 'EOF'
MIT License

Copyright (c) 2026 debbol

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
EOF

git add LICENSE
git commit -m "Add MIT license"
git push origin main
