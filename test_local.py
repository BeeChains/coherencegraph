import urllib.request
import json
import time

# Wait for server to start
time.sleep(2)

# Test health endpoint
try:
    req = urllib.request.Request('http://127.0.0.1:8000/health')
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read())
        print("HEALTH:", json.dumps(data, indent=2))
except Exception as e:
    print("HEALTH ERROR:", e)

# Test scoring endpoint
try:
    payload = json.dumps({
        "prompt": "Write a blog post about the future of AI agents in 2026",
        "output": "AI agents are transforming how businesses operate. In 2026, we see three key trends: autonomous workflows, multi-agent coordination, and coherence governance. Companies that adopt observer-layer architecture will outperform those that don't. The key insight: agents without self-awareness are ungovernable. Every agent needs a coherence filter.",
        "content_type": "general",
        "source": "test"
    }).encode()
    req = urllib.request.Request('http://127.0.0.1:8000/v1/score', data=payload, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
        print("SCORE:", json.dumps(data, indent=2))
except Exception as e:
    print("SCORE ERROR:", e)

# Test graph stats
try:
    req = urllib.request.Request('http://127.0.0.1:8000/v1/graph/stats')
    with urllib.request.urlopen(req, timeout=5) as resp:
        data = json.loads(resp.read())
        print("STATS:", json.dumps(data, indent=2))
except Exception as e:
    print("STATS ERROR:", e)

print("ALL_TESTS_COMPLETE")
