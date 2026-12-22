"""Community routine steps remain bounded and side-effect-free."""
import unittest
from hologram.catalog import validate


class RoutineCatalogTests(unittest.TestCase):
    def test_three_information_steps(self):
        recipe = {'phrase': 'morning briefing', 'steps': [
            {'kind': 'date', 'city': 'Delhi'},
            {'kind': 'weather', 'city': 'Delhi'},
            {'kind': 'headlines'},
        ]}
        self.assertEqual(validate({'version': 1, 'skills': [recipe]})['skills'][0], recipe)
        recipe['steps'].append({'kind': 'time', 'city': 'Delhi'})
        with self.assertRaises(ValueError):
            validate({'version': 1, 'skills': [recipe]})

    def test_timer_cannot_be_combined(self):
        with self.assertRaises(ValueError):
            validate({'version': 1, 'skills': [{'phrase': 'test routine', 'steps': [
                {'kind': 'timer', 'minutes': 5}, {'kind': 'headlines'}]}]})

if __name__ == '__main__':
    unittest.main()
