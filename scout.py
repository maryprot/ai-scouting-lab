"""Rank synthetic agent assessments. No network calls or external packages."""
import argparse
import unittest
from statistics import median


EXAMPLE = {
    'Резюме звонка': [3, 4, 3],
    'Подсказка допродажи': [5, 2, 5],
    'Напоминание о записи': [5, 4, 5],
}


def prioritize(ideas):
    """Return ranked candidates and a separate queue for manual review."""
    candidates, review = [], []
    for name, scores in ideas.items():
        if len(scores) != 3 or any(type(s) is not int or not 1 <= s <= 5 for s in scores):
            raise ValueError(f'{name}: нужны три целые оценки от 1 до 5')
        spread = max(scores) - min(scores)
        row = (name, median(scores), spread)
        if spread > 1:
            review.append(row)
        else:
            candidates.append(row)
    candidates.sort(key=lambda row: (-row[1], row[2], row[0]))
    return candidates, review


class TestScouting(unittest.TestCase):
    def test_decision(self):
        ranked, review = prioritize(EXAMPLE)
        self.assertEqual(ranked, [('Напоминание о записи', 5, 1), ('Резюме звонка', 3, 1)])
        self.assertEqual(review, [('Подсказка допродажи', 5, 3)])

    def test_boundary(self):
        ranked, review = prioritize({'A': [3, 3, 4], 'B': [3, 3, 5]})
        self.assertEqual(ranked, [('A', 3, 1)])
        self.assertEqual(review, [('B', 3, 2)])

    def test_invalid_input(self):
        for scores in ([], [1, 2], [0, 3, 3], [4, 6, 5], [True, 1, 2]):
            with self.assertRaises(ValueError):
                prioritize({'X': scores})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true', help='Run unit tests')
    if parser.parse_args().test:
        unittest.main(argv=['scout.py'])
    else:
        for title, rows in zip(('Кандидаты на пилот', 'Проверить вручную'), prioritize(EXAMPLE)):
            print(title)
            for name, score, spread in rows:
                print(f'  {name} | медиана {score} | разброс {spread}')
