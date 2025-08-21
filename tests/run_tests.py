#!/usr/bin/env python3
"""
Скрипт для запуска всех тестов Suno Formatter Bot
"""

import unittest
import sys
import os

# Добавляем корневую папку проекта в путь
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

def run_all_tests():
    """Запускает все тесты"""
    # Находим все тесты
    test_loader = unittest.TestLoader()
    test_suite = test_loader.discover('tests', pattern='test_*.py')

    # Запускаем тесты
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    # Возвращаем код результата
    return 0 if result.wasSuccessful() else 1

def run_specific_test(test_name):
    """Запускает конкретный тест"""
    test_loader = unittest.TestLoader()

    try:
        suite = test_loader.loadTestsFromName(f'tests.{test_name}')
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        return 0 if result.wasSuccessful() else 1
    except Exception as e:
        print(f"Ошибка при загрузке теста {test_name}: {e}")
        return 1

if __name__ == '__main__':
    print("🧪 Запуск тестов Suno Formatter Bot\n")

    if len(sys.argv) > 1:
        # Запуск конкретного теста
        test_name = sys.argv[1]
        print(f"Запуск теста: {test_name}")
        exit_code = run_specific_test(test_name)
    else:
        # Запуск всех тестов
        print("Запуск всех тестов...")
        exit_code = run_all_tests()

    if exit_code == 0:
        print("\n✅ Все тесты прошли успешно!")
    else:
        print("\n❌ Некоторые тесты завершились с ошибками")

    sys.exit(exit_code)
