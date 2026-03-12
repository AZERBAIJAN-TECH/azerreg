import random
import string
from registrator import (
    load_nicknames,
    modify_case,
    add_random_letters,
    add_random_numbers,
    generate_username
)

def test_nickname_generation(num_tests=10):
    """Тестирует генерацию никнеймов и показывает процесс их создания"""
    print("=== Тестирование генерации никнеймов ===\n")
    
    # Загружаем базовые никнеймы
    base_nicknames = load_nicknames()
    if not base_nicknames:
        print("❌ Ошибка: файл nicknames.txt не найден или пуст!")
        return
        
    print(f"✓ Загружено {len(base_nicknames)} базовых никнеймов")
    print("Примеры базовых никнеймов:", ", ".join(random.sample(base_nicknames, min(5, len(base_nicknames)))))
    
    print("\n=== Генерация тестовых никнеймов ===")
    for i in range(num_tests):
        print(f"\nТест {i + 1}:")
        
        # Выбираем базовый никнейм
        base = random.choice(base_nicknames)
        print(f"1. Базовый никнейм: {base}")
        
        # Пробуем изменить регистр
        if random.random() < 0.7:
            modified = modify_case(base)
            print(f"2. После изменения регистра: {modified}")
            base = modified
        else:
            print("2. Регистр не изменён")
        
        # Пробуем добавить буквы
        if random.random() < 0.6:
            position = random.choice(['start', 'end', 'both'])
            modified = add_random_letters(base, position)
            print(f"3. После добавления букв ({position}): {modified}")
            base = modified
        else:
            print("3. Буквы не добавлены")
        
        # Пробуем добавить цифры
        if random.random() < 0.7:
            position = random.choice(['end', 'end', 'both'])
            modified = add_random_numbers(base, position)
            print(f"4. После добавления цифр ({position}): {modified}")
        else:
            print("4. Цифры не добавлены")
            
    print("\n=== Быстрая генерация 10 никнеймов ===")
    for _ in range(10):
        print(generate_username())

if __name__ == "__main__":
    while True:
        try:
            num = int(input("\nВведите количество тестов для генерации (или 0 для выхода): "))
            if num == 0:
                break
            if num < 0:
                print("Количество тестов должно быть положительным числом!")
                continue
            test_nickname_generation(num)
        except ValueError:
            print("Пожалуйста, введите корректное число!") 