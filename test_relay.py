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
    def test_local_history(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(
            Relay, 'DB', Path(folder)/'test.db'
        ), patch.object(Relay, 'ask', return_value='**OK**'):
            Relay.initialize()
            first = Relay.submit('中文测试', 'both')['id']

            second = Relay.submit('another', 'g')['id']
            import time
            for _ in range(200):
                if not Relay.running:
                    break
                time.sleep(0.01)
            self.assertFalse(Relay.running)
            Relay.initialize()
            view = Relay.history(first, None)
            self.assertEqual(view['tasks'][0]['id'], second)
            self.assertEqual(view['task']['rows'][-1]['text'], '**OK**')
            self.assertIsNone(Relay.history(first, view['task']['version'])['task'])
            Relay.remove(first)
            self.assertIsNone(Relay.history(first, None)['task'])
            self.assertEqual(Relay.history(second, None)['task']['state'], 'done')


if __name__ == '__main__':
    unittest.main()
