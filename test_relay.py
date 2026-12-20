import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch
import Relay


class RelayTests(unittest.TestCase):
    def test_single(self):
        for mode in ('g', 'k'):
            rows = []
            with patch.object(Relay, 'ask', return_value='OK') as ask:
                Relay.process('hello', mode, rows.append)
                ask.assert_called_once_with(mode, 'hello')
            self.assertEqual(rows, [{'id': mode, 'text': 'OK'}])

    def test_merge(self):
        rows = []
        with patch.object(Relay, 'ask', side_effect=lambda key, q: key + '-answer') as ask:
            Relay.process('hello', 'both', rows.append)
            self.assertEqual(ask.call_count, 3)
            key, prompt = ask.call_args.args
            self.assertEqual(key, 'g')
            for term in ('hello', 'k-answer', 'g-answer'):
                self.assertIn(term, prompt)
        self.assertEqual(rows[-1]['id'], 's')

    def test_partial_failure(self):
        def reply(key, prompt):
            if key == 'k':
                raise ValueError('offline')
            return 'OK'
        rows = []
        with patch.object(Relay, 'ask', side_effect=reply) as ask:
            Relay.process('hello', 'both', rows.append)
            self.assertEqual(ask.call_count, 2)
        self.assertIn({'id': 'g', 'text': 'OK'}, rows)
        self.assertIn('error', rows[-1])


class HistoryTests(unittest.TestCase):
    def wait_done(self):
        import time
        for _ in range(200):
            if not Relay.running:
                return
            time.sleep(0.01)
        self.fail('Worker timed out')

    def test_upgrade_and_continue(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(
            Relay, 'DB', Path(folder)/'test.db'
        ), patch.object(Relay, 'ask', return_value='new answer') as call:
            Relay.initialize()
            with Relay.database() as db:
                db.execute('DROP TABLE links')
                db.execute('INSERT INTO tasks VALUES(?,?,?,?,?,?,?,?)',
                           ('old','title','first','g',1,'done','[{"text":"old answer"}]',2))
            Relay.initialize()
            Relay.submit('other conversation', 'g')
            self.wait_done()
            Relay.submit('follow-up','k','old')
            self.wait_done()
            text=call.call_args.args[1]
            self.assertIn('old answer',text)
            self.assertNotIn('other conversation',text)
            view=Relay.history('old',None)
            self.assertEqual(len(view['tasks']),2)
            self.assertEqual(len(view['task']['turns']),2)
            self.assertEqual(view['task']['turns'][-1]['q'],'follow-up')
            Relay.remove('old')
            self.assertEqual(len(Relay.history('',None)['tasks']),1)

    def test_local_history(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(
            Relay, 'DB', Path(folder)/'test.db'
        ), patch.object(Relay, 'ask', return_value='**OK**'):
            Relay.initialize()
            first = Relay.submit('中文测试', 'both')['id']

            second = Relay.submit('another', 'g')['id']
            self.wait_done()
            Relay.initialize()
            view = Relay.history(first, None)
            self.assertEqual(view['tasks'][0]['id'], second)
            self.assertEqual(view['task']['turns'][-1]['rows'][-1]['text'], '**OK**')
            self.assertIsNone(Relay.history(first, view['task']['version'])['task'])
            Relay.remove(first)
            self.assertIsNone(Relay.history(first, None)['task'])
            self.assertEqual(Relay.history(second, None)['task']['turns'][-1]['state'], 'done')


if __name__ == '__main__':
    unittest.main()
