# api_resolver.py - HTTP API for index resolution

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class IndexAPIHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        
        # Endpoint: GET /resolve?name=weather.acme.internal
        if parsed.path == '/resolve':
            query = parse_qs(parsed.query)
            agent_name = query.get('name', [None])[0]
            
            if not agent_name:
                self.send_json(400, {"error": "Missing 'name' parameter"})
                return
            
            # Load index and lookup
            with open('index.json', 'r') as f:
                index = json.load(f)
            
            # Find agent
            agent_addr = None
            for agent in index['agents']:
                if agent['agent_name'] == agent_name:
                    agent_addr = agent
                    break
            
            if agent_addr:
                self.send_json(200, {
                    "status": "found",
                    "agent_addr": agent_addr
                })
            else:
                self.send_json(404, {
                    "status": "not_found",
                    "agent_name": agent_name
                })
        
        # Endpoint: GET /list
        elif parsed.path == '/list':
            with open('index.json', 'r') as f:
                index = json.load(f)
            agents = [a['agent_name'] for a in index['agents']]
            self.send_json(200, {"agents": agents})
        
        else:
            self.send_json(404, {"error": "Not found"})
    
    def send_json(self, status, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())

# Run server
if __name__ == "__main__":
    port = 8080
    server = HTTPServer(('localhost', port), IndexAPIHandler)
    print(f"Index Resolution API running on http://localhost:{port}")
    print(f"  GET /resolve?name=weather.acme.internal")
    print(f"  GET /list")
    server.serve_forever()