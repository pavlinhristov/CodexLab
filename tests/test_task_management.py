
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from app.main import app
from app import store


class TaskManagementTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.store_patch = patch.object(store, 'DATA_FILE', Path(self.directory.name) / 'tasks.json')
        self.store_patch.start()
        self.addCleanup(self.store_patch.stop)
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://test')
        self.addAsyncCleanup(self.client.aclose)

    async def create(self, title, priority):
        response = await self.client.post('/tasks', json={'title': title, 'priority': priority})
        self.assertEqual(response.status_code, 201)
        return response.json()['id']

    async def test_edit_reopen_and_delete_persist(self):
        task_id = await self.create('Original task', 'low')
        response = await self.client.put(f'/tasks/{task_id}', json={'title': 'Updated task', 'description': 'details', 'priority': 'high'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual((await self.client.get(f'/tasks/{task_id}')).json()['title'], 'Updated task')
        self.assertEqual((await self.client.post(f'/tasks/{task_id}/complete')).json()['status'], 'done')
        reopened = (await self.client.post(f'/tasks/{task_id}/reopen')).json()
        self.assertEqual(reopened['status'], 'open')
        self.assertIsNone(reopened['completed_at'])
        self.assertIsNone((await self.client.get(f'/tasks/{task_id}')).json()['completed_at'])
        self.assertEqual((await self.client.delete(f'/tasks/{task_id}')).status_code, 204)
        self.assertEqual((await self.client.get(f'/tasks/{task_id}')).status_code, 404)
        for method, path, kwargs in [('put', f'/tasks/{task_id}', {'json': {'title': 'Valid title'}}), ('post', f'/tasks/{task_id}/reopen', {}), ('delete', f'/tasks/{task_id}', {})]:
            self.assertEqual((await getattr(self.client, method)(path, **kwargs)).status_code, 404)

    async def test_priority_filter_sort_and_existing_filters(self):
        low = await self.create('Plan low', 'low')
        high = await self.create('Plan high', 'high')
        medium = await self.create('Plan medium', 'medium')
        await self.client.post(f'/tasks/{high}/complete')
        results = (await self.client.get('/tasks', params={'sort': 'priority'})).json()
        self.assertEqual([t['id'] for t in results], [high, medium, low])
        results = (await self.client.get('/tasks', params={'status': 'open', 'q': 'PLAN', 'priority': 'medium'})).json()
        self.assertEqual([t['id'] for t in results], [medium])
        self.assertEqual((await self.client.get('/tasks', params={'priority': 'urgent'})).status_code, 422)
        self.assertEqual((await self.client.put(f'/tasks/{low}', json={'title': 'x'})).status_code, 422)

    async def test_github_links_validate_and_return_status(self):
        self.assertEqual((await self.client.post('/tasks', json={'title': 'Bad link', 'github_url': 'https://example.com/a'})).status_code, 422)
        response = await self.client.post('/tasks', json={'title': 'Linked task', 'github_url': 'https://github.com/owner/repo/issues/12'})
        task_id = response.json()['id']
        self.assertEqual((await self.client.get(f'/tasks/{task_id}')).json()['github_url'], 'https://github.com/owner/repo/issues/12')
        with patch('app.mcp_server._github', return_value={'title': 'Issue', 'state': 'open'}):
            self.assertEqual((await self.client.get(f'/tasks/{task_id}/github')).json()['state'], 'open')


if __name__ == '__main__':
    unittest.main()
