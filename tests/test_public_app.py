import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from public_app import app, public_surface
import httpx

class PublicSafety(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='https://example.test')
    async def asyncTearDown(self):
        await self.client.aclose()
    async def test_presentation_without_operational_connections(self):
        r = await self.client.get('/')
        self.assertEqual(r.status_code, 200)
        self.assertIn('public-mode-notice', r.text)
        self.assertNotIn('new WebSocket(', r.text)
        self.assertNotIn('await fetch(', r.text)
        self.assertIn('No mission has been executed.', r.text)
        self.assertNotIn('192.168.1.4', r.text)
        self.assertIn('noindex', r.headers['x-robots-tag'])
    async def test_cannot_invoke_or_read_private_routes(self):
        for method in ['GET','POST','PUT','DELETE','OPTIONS']:
            for path in ['/api/v1/mission','/api/v1/approve','/api/v1/agents-status','/api/unknown','/ws/logs']:
                r = await self.client.request(method, path, json={})
                self.assertEqual(r.status_code, 403, (method,path))
    async def test_health_truth_and_unknown_paths(self):
        data = (await self.client.get('/healthz')).json()
        self.assertFalse(data['execution_enabled'])
        self.assertFalse(data['telemetry_verified'])
        self.assertEqual((await self.client.get('/.env')).status_code,404)
        self.assertEqual((await self.client.get('/docs')).status_code,404)
    async def test_websocket_closed_before_accept(self):
        messages=[]
        async def send(message): messages.append(message)
        async def receive(): return {'type':'websocket.connect'}
        await public_surface({'type':'websocket'}, receive, send)
        self.assertEqual(messages,[{'type':'websocket.close','code':1008}])

if __name__ == '__main__': unittest.main()
