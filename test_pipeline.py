import unittest
from unittest.mock import Mock, call, patch

import requests

from pipeline import MAX_RETRY_DELAY, REQUEST_TIMEOUT, PubSubToBetterStack


class PubSubToBetterStackTest(unittest.TestCase):
    @patch('pipeline.time.sleep')
    @patch('pipeline.requests.post')
    def test_requests_time_out_and_retries_are_bounded(self, post, sleep):
        rate_limited = Mock(status_code=429, headers={'Retry-After': '600'})
        post.side_effect = [requests.Timeout('stalled'), rate_limited, requests.Timeout('stalled')]
        sender = PubSubToBetterStack(
            'token',
            'https://example.com',
            100,
            max_retries=3,
            initial_retry_delay=1
        )
        sender.batch = [{'message': 'hello'}]

        sender._send_batch_with_retry()

        self.assertEqual(post.call_count, 3)
        self.assertTrue(all(request.kwargs['timeout'] == REQUEST_TIMEOUT for request in post.call_args_list))
        self.assertEqual(sleep.call_args_list, [call(1), call(MAX_RETRY_DELAY)])
        self.assertEqual(sender.batch, [{'message': 'hello'}])


if __name__ == '__main__':
    unittest.main()
