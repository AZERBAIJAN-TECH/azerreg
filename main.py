import subprocess
import time
import os
import signal
import sys

def start_confirmer():
    """Запускает confirmer.py в фоновом режиме"""
    print("\nЗапуск confirmer.py в фоновом режиме...")
    # Запускаем confirmer.py как отдельный процесс
    confirmer_process = subprocess.Popen(['python', 'confirmer.py'])
    return confirmer_process

def modify_registrator():
    """Модифицирует registrator.py для работы в цикле"""
    with open('registrator.py', 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Добавляем функцию для циклической работы
    if 'def run_registration_cycle(num_accounts):' not in content:
        new_content = content.replace(
            'if __name__ == "__main__":\n    register_account()',
            '''def run_registration_cycle(num_accounts):
    """Запускает цикл регистрации заданного количества аккаунтов"""
    for i in range(num_accounts):
        print(f"\\n=== Регистрация аккаунта {i + 1}/{num_accounts} ===")
        register_account()
        if i < num_accounts - 1:  # Если это не последний аккаунт
            print("\\nОжидание 5 секунд перед следующей регистрацией...")
            time.sleep(5)
    print("\\nРегистрация всех аккаунтов завершена!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        num_accounts = int(sys.argv[1])
        run_registration_cycle(num_accounts)
    else:
        register_account()''')
        
        with open('registrator.py', 'w', encoding='utf-8') as file:
            file.write(new_content)

def main():
    print("=== Автоматическая регистрация аккаунтов SS14 ===")
    
    # Запрашиваем количество аккаунтов
    while True:
        try:
            num_accounts = int(input("\nВведите количество аккаунтов для регистрации: "))
            if num_accounts <= 0:
                print("Количество аккаунтов должно быть положительным числом!")
                continue
            break
        except ValueError:
            print("Пожалуйста, введите корректное число!")
    
    # Модифицируем registrator.py для работы в цикле
    modify_registrator()
    
    # Запускаем confirmer.py в фоновом режиме
    confirmer_process = start_confirmer()
    
    try:
        print(f"\nНачинаем регистрацию {num_accounts} аккаунтов...")
        # Запускаем registrator.py с указанным количеством аккаунтов
        reg_process = subprocess.Popen(['python', 'registrator.py', str(num_accounts)])
        reg_process.wait()  # Ждем завершения всех регистраций
        
        print("\nРегистрация всех аккаунтов завершена!")
        print("Confirmer.py продолжает работать в фоновом режиме.")
        print("Нажмите Ctrl+C для завершения работы...")
        
        # Ждем, пока пользователь не нажмет Ctrl+C
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\nЗавершение работы...")
        # Завершаем все процессы
        if confirmer_process:
            confirmer_process.terminate()
        if reg_process:
            reg_process.terminate()
    
    print("Работа скрипта завершена.")

if __name__ == "__main__":
    main() 