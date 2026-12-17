"""Knowledge routing: sourced history, honest freshness and privacy."""
import unittest
from unittest.mock import patch
from hologram import skills


class KnowledgeTests(unittest.TestCase):
    def test_history_goes_to_encyclopedia_even_with_model(self):
        with patch.object(skills, 'wiki', return_value={'text': 'source overview', 'source': 'Wikipedia'}) as wiki, \
             patch.object(skills, 'ask_provider', side_effect=AssertionError('not a live source')):
            for question, topic in [('When did the French Revolution start?', 'french revolution'),
                                    ('फ्रांसीसी क्रांति कब हुई?', 'फ्रांसीसी क्रांति')]:
                skills.answer(question, key='configured')
                self.assertEqual(wiki.call_args.args[0], topic)

    def test_personal_history_not_sent_to_search(self):
        with patch.object(skills, 'wiki', side_effect=AssertionError('private query sent to wiki')):
            skills.answer('when was my birthday', 'en')

    def test_current_question_asks_for_explicit_search(self):
        with patch.object(skills, 'ask_provider', side_effect=AssertionError('not live')), \
             patch.object(skills, 'public_search', side_effect=AssertionError('not explicit')):
            result = skills.answer('who is the current president of india', 'en', key='configured')
            self.assertEqual(result['source'], 'Live information')
            self.assertIn('search the web', result['text'])

    def test_explicit_search_still_works(self):
        with patch.object(skills, 'public_search', return_value={'source': 'Brave Search', 'text': 'found'}) as search:
            skills.answer('search the web for current president of india', 'en', search_key='configured')
            search.assert_called_once()

    def test_provider_told_not_to_predict_certainty(self):
        data = {'choices': [{'message': {'content': 'This is uncertain.'}}]}
        with patch.object(skills, 'fetch_json', return_value=data) as fetch:
            skills.ask_provider('what will happen', 'en', [], 'key', 'model')
            self.assertIn('never present predictions as certain', fetch.call_args.kwargs['body']['messages'][0]['content'])

if __name__ == '__main__':
    unittest.main()
