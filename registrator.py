import random
import string
import time
import json
import os
import subprocess
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import sys
import uuid

SAVED_CREDS_FILE = 'accounts.txt'
USED_EMAILS_FILE = 'used_emails.txt'
NICKNAMES_FILE = 'nicknames.txt'

def load_used_emails():
    """Загружает список использованных email адресов"""
    if not os.path.exists(USED_EMAILS_FILE):
        return set()
    with open(USED_EMAILS_FILE, 'r') as f:
        return set(line.strip() for line in f.readlines())

def add_used_email(email):
    """Добавляет email в список использованных"""
    with open(USED_EMAILS_FILE, 'a') as f:
        f.write(f"{email}\n")

def generate_unique_email():
    """Генерирует уникальный email, который ещё не использовался"""
    used_emails = load_used_emails()
    while True:
        email = generate_email()
        if email not in used_emails:
            add_used_email(email)
            return email

def get_default_profile():
    """Возвращает путь к профилю Chrome по умолчанию"""
    return "Default"

def generate_password(length=12):
    characters = string.ascii_letters + string.digits + string.punctuation
    return ''.join(random.choices(characters, k=length))

def load_nicknames():
    """Загружает список никнеймов из файла"""
    if not os.path.exists(NICKNAMES_FILE):
        print(f"Файл {NICKNAMES_FILE} не найден! Используем стандартную генерацию имён.")
        return []
    with open(NICKNAMES_FILE, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f.readlines() if line.strip()]

def modify_case(nickname):
    """Меняет регистр случайной буквы в никнейме"""
    if not nickname:
        return nickname
    pos = random.randint(0, len(nickname) - 1)
    return nickname[:pos] + nickname[pos].swapcase() + nickname[pos + 1:]

def add_random_letters(nickname, position='both'):
    """Добавляет 1-2 случайные буквы в начало/конец/оба конца никнейма"""
    letters = string.ascii_letters
    num_letters = random.randint(1, 2)
    random_letters = ''.join(random.choices(letters, k=num_letters))
    
    if position == 'start':
        return random_letters + nickname
    elif position == 'end':
        return nickname + random_letters
    else:  # both
        return random_letters + nickname + ''.join(random.choices(letters, k=random.randint(1, 2)))

def add_random_numbers(nickname, position='both'):
    """Добавляет 1-2 случайные цифры в начало/конец/оба конца никнейма"""
    num_digits = random.randint(1, 2)  # Уменьшаем максимальное количество цифр до 2
    random_numbers = ''.join(random.choices(string.digits, k=num_digits))
    
    if position == 'start':
        return random_numbers + nickname
    elif position == 'end':
        return nickname + random_numbers
    else:  # both
        return random_numbers + nickname + random.choice(string.digits)  # В конце только одна цифра

def generate_username():
    """Генерирует модифицированный никнейм на основе списка"""
    nicknames = load_nicknames()
    if not nicknames:
        # Если файл не найден или пуст, используем старый метод
        characters = string.ascii_letters + string.digits
        return ''.join(random.choices(characters, k=8))
    
    # Выбираем случайный никнейм из списка
    nickname = random.choice(nicknames)
    
    # С вероятностью 70% меняем регистр случайной буквы
    if random.random() < 0.7:
        nickname = modify_case(nickname)
    
    # Добавляем случайные буквы (в начало/конец/оба конца)
    if random.random() < 0.6:  # 60% шанс
        position = random.choice(['start', 'end', 'both'])
        nickname = add_random_letters(nickname, position)
    
    # Добавляем случайные цифры с меньшей вероятностью
    if random.random() < 0.7:  # Уменьшаем вероятность добавления цифр до 70%
        position = random.choice(['end', 'end', 'both'])  # Увеличиваем шанс добавления только в конец
        nickname = add_random_numbers(nickname, position)
    
    return nickname

def generate_email():
    """Генерирует email с добавлением случайной строки после +"""
    base_email = "" # your username!!!
    domain = "" # your domain!!!
    # Генерируем случайную строку напрямую
    random_part = ''.join(random.choices(string.ascii_letters + string.digits, k=6))
    return f"{base_email}+{random_part}{domain}"

def save_credentials(username, password, email):
    with open(SAVED_CREDS_FILE, 'a') as f:
        f.write(f'{username}:{password}\n')

def wait_for_hcaptcha(driver, wait):
    """Ожидает решения hCaptcha"""
    max_attempts = 60  # 60 * 2 = 120 секунд максимального ожидания
    print("\nОжидание hCaptcha...")
    print("Для продолжения необходимо решить капчу вручную.")
    print("Статус проверки:")
    
    for attempt in range(max_attempts):
        try:
            # Проверяем наличие фрейма капчи
            iframes = driver.find_elements(By.TAG_NAME, "iframe")
            captcha_frame = None
            for frame in iframes:
                if "hcaptcha" in frame.get_attribute("src").lower():
                    captcha_frame = frame
                    break
            
            if not captcha_frame:
                print("- Фрейм капчи не найден, возможно, она еще не загрузилась")
                time.sleep(2)
                continue

            # Переключаемся на фрейм капчи
            driver.switch_to.frame(captcha_frame)
            
            try:
                # Ждем появления чекбокса капчи
                checkbox = wait.until(EC.presence_of_element_located((By.ID, "checkbox")))
                if not checkbox.is_selected():
                    print("- Найден чекбокс капчи, пробуем кликнуть...")
                    checkbox.click()
                    print("✓ Клик по капче выполнен")
            except Exception as e:
                print(f"- Ошибка при клике по капче: {str(e)}")
            finally:
                # Возвращаемся к основному контенту
                driver.switch_to.default_content()
                
            # Проверяем ответ капчи
            response = driver.find_element(By.NAME, "h-captcha-response").get_attribute("value")
            if response and len(response) > 0:
                print("\n✓ Капча успешно решена!")
                print("Ожидание 2 секунды для обработки...")
                time.sleep(2)
                return True
            
            # Проверяем состояние кнопки Register
            register_button = driver.find_element(By.ID, "registerButton")
            if not register_button.get_property("disabled"):
                print("\n✓ Кнопка Register активна, капча подтверждена!")
                print("Ожидание 2 секунды для обработки...")
                time.sleep(2)
                return True
                
            if attempt % 5 == 0:  # Каждые 10 секунд
                print(f"- Ожидание решения... Прошло {attempt * 2} сек.")
                print("- Кнопка Register пока неактивна")
                print("- Ответ капчи пока не получен")
                
        except Exception as e:
            if attempt % 5 == 0:
                print(f"- Ошибка проверки: {str(e)}")
        
        time.sleep(2)
    
    print("\n❌ Время ожидания капчи истекло (2 минуты)")
    print("Возможные причины:")
    print("1. Капча не была решена вручную")
    print("2. Проблемы с загрузкой капчи")
    print("3. Сайт не принял решение капчи")
    return False

def register_account():
    """Выполняет процесс регистрации"""
    driver = None
    try:
        user_data_dir = os.path.join(os.path.expanduser("~"), "chrome_autoreg_profiles", str(uuid.uuid4()))
        os.makedirs(user_data_dir, exist_ok=True)
        
        # Инициализация драйвера
        options = Options()
        
        # Добавляем настройки профиля
        options.add_argument(f"user-data-dir={user_data_dir}")
        options.add_argument(f"profile-directory=Default")  # Используем профиль по умолчанию
        
        # Добавляем настройки для обхода ошибок
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        
        # Путь к исполняемому файлу Chrome
        chrome_path = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
        if not os.path.exists(chrome_path):
            chrome_path = "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"
        
        options.binary_location = chrome_path
        
        driver = None
        retry_count = 0
        while driver is None and retry_count < 3:
            try:
                # Пытаемся закрыть Chrome более мягко
                try:
                    subprocess.run(['taskkill', '/f', '/im', 'chrome.exe'], 
                                 stdout=subprocess.DEVNULL, 
                                 stderr=subprocess.DEVNULL)
                except:
                    pass
                
                time.sleep(3)  # Увеличиваем время ожидания
                
                driver = webdriver.Chrome(options=options)
                
                # Скрываем следы автоматизации
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                break
                
            except Exception as e:
                print(f"Ошибка инициализации драйвера: {e}. Попытка {retry_count + 1}/3")
                retry_count += 1
                time.sleep(3)
        
        if driver is None:
            raise Exception("Не удалось инициализировать Chrome драйвер после 3 попыток")

        wait = WebDriverWait(driver, 20)
        
        # Переход на страницу регистрации
        print("Переход на страницу регистрации...")
        driver.get("https://account.spacestation14.com/Identity/Account/Register")
        time.sleep(5)
        
        # Генерация данных
        email = generate_unique_email()
        username = generate_username()
        password = generate_password()
        
        print(f"Генерируем данные для регистрации:")
        print(f"Email: {email}")
        print(f"Username: {username}")
        print(f"Password: {password}")
        
        # Заполнение формы
        print("Поиск полей формы...")
        username_field = wait.until(EC.presence_of_element_located((By.NAME, "Input.Username")))
        email_field = wait.until(EC.presence_of_element_located((By.NAME, "Input.Email")))
        password_field = wait.until(EC.presence_of_element_located((By.NAME, "Input.Password")))
        confirm_password_field = wait.until(EC.presence_of_element_located((By.NAME, "Input.ConfirmPassword")))
        
        # Ввод данных
        username_field.send_keys(username)
        email_field.send_keys(email)
        password_field.send_keys(password)
        confirm_password_field.send_keys(password)
        
        # Отмечаем чекбокс возраста
        age_check = wait.until(EC.presence_of_element_located((By.ID, "13CheckBox")))
        if not age_check.is_selected():
            age_check.click()
        
        # Сохраняем учетные данные
        save_credentials(username, password, email)
        
        # Ждем появления hCaptcha
        print("Ожидание появления hCaptcha...")
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "h-captcha")))
        
        # Ждем решения hCaptcha
        if not wait_for_hcaptcha(driver, wait):
            print("hCaptcha не была решена за отведенное время")
            time.sleep(3)  # Даем время прочитать сообщение
            return
        
        # Нажимаем кнопку Register
        print("Нажатие кнопки Register...")
        register_button = wait.until(EC.element_to_be_clickable((By.ID, "registerButton")))
        register_button.click()
        
        # Ожидаем завершения регистрации
        print("Ожидание завершения регистрации...")
        WebDriverWait(driver, 120).until(
            EC.staleness_of(register_button)
        )
        
        print("Регистрация успешно завершена!")
        time.sleep(2)  # Даем время прочитать сообщение об успехе
        
    except TimeoutException as e:
        print(f"\nОшибка: время ожидания истекло.")
        print(f"Детали: {str(e)}")
        print(f"Текущий URL: {driver.current_url if driver else 'неизвестно'}")
        time.sleep(3)  # Даем время прочитать сообщение об ошибке
    except Exception as e:
        print(f"\nПроизошла ошибка: {str(e)}")
        time.sleep(3)  # Даем время прочитать сообщение об ошибке
    finally:
        if driver:
            driver.quit()

def run_registration_cycle(num_accounts):
    """Запускает цикл регистрации заданного количества аккаунтов"""
    for i in range(num_accounts):
        print(f"\n=== Регистрация аккаунта {i + 1}/{num_accounts} ===")
        register_account()
        if i < num_accounts - 1:  # Если это не последний аккаунт
            print("\nОжидание 5 секунд перед следующей регистрацией...")
            time.sleep(5)
    print("\nРегистрация всех аккаунтов завершена!")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        num_accounts = int(sys.argv[1])
        run_registration_cycle(num_accounts)
    else:
        register_account()

