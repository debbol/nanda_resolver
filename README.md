# Nanda Resolver - Decentralized Agent Identity & Resolution System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

## Overview

Nanda Resolver implements a decentralized agent identity and routing system based on the **AgentAddr** architecture. It provides cryptographic identity verification, dynamic endpoint resolution, and real-time credential revocation checking.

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
git clone https://github.com/YOUR_USERNAME/nanda_resolver.git
cd nanda_resolver
