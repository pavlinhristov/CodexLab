import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import service, store


class TaskBehaviorTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'tasks.json'
        self.path.write_text(json.dumps([
            {'id': 1, 'title': 'Launch plan', 'description': 'Prepare notes', 'status': 'open', 'completed_at': None},
            {'id': 2, 'title': 'Other', 'description': 'LAUNCH report', 'status': 'done', 'completed_at': 'earlier'},
        ]), encoding='utf-8')
        self.patcher = patch.object(store, 'DATA_FILE', self.path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_status_filter(self):
        self.assertEqual([t['id'] for t in service.list_tasks(status='open')], [1])
        self.assertEqual([t['id'] for t in service.list_tasks(status='done')], [2])

    def test_completion_persists(self):
        service.complete_task(1)
        task = service.get_task(1)
        self.assertEqual(task['status'], 'done')
        self.assertIsNotNone(task['completed_at'])

    def test_search_and_combined_filters(self):
        self.assertEqual([t['id'] for t in service.list_tasks(q='launch')], [1, 2])
        self.assertEqual([t['id'] for t in service.list_tasks(q='UNCH PL')], [1])
        self.assertEqual([t['id'] for t in service.list_tasks(q='unch REP')], [2])
        self.assertEqual([t['id'] for t in service.list_tasks(q='NOT FOUND')], [])
        self.assertEqual([t['id'] for t in service.list_tasks(status='done', q='launch')], [2])
        self.assertEqual([t['id'] for t in service.list_tasks()], [1, 2])
        self.assertEqual([t['id'] for t in service.list_tasks(status='open')], [1])


if __name__ == '__main__':
    unittest.main()
