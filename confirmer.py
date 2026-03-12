import imaplib
import email
from email.header import decode_header
from bs4 import BeautifulSoup
import webbrowser
import time
import ssl
import signal
import sys
import keyboard
import threading
import json
from datetime import datetime, timedelta

# Настройки IMAP
IMAP_SERVER = "imap.example.com"  # Измените на ваш IMAP сервер
IMAP_PORT = 1111  # Стандартный порт для IMAP с SSL
EMAIL = "user@example.com"  # Ваш email
PASSWORD = "password"  # Ваш пароль

# Настройки мониторинга
CHECK_INTERVAL = 1  # Интервал проверки в секундах
CONNECTION_TIMEOUT = 10  # Таймаут соединения в секундах
EXIT_KEY = 'q'  # Клавиша для выхода
MAX_EMAIL_AGE = 300  # Максимальный возраст письма в секундах (5 минут)

# Глобальные переменные для кэширования
ssl_context = None
mail_connection = None
PROCESSED_EMAILS_FILE = 'processed_emails.json'

def load_processed_emails():
    """Загружает список обработанных писем из файла"""
    try:
        with open(PROCESSED_EMAILS_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_processed_email(message_id):
    """Сохраняет ID обработанного письма в файл"""
    processed_emails = load_processed_emails()
    if message_id not in processed_emails:
        processed_emails.append(message_id)
        with open(PROCESSED_EMAILS_FILE, 'w') as f:
            json.dump(processed_emails, f)

def cleanup_old_emails():
    """Очищает список обработанных писем, оставляя только последние 100"""
    processed_emails = load_processed_emails()
    if len(processed_emails) > 100:
        processed_emails = processed_emails[-100:]
        with open(PROCESSED_EMAILS_FILE, 'w') as f:
            json.dump(processed_emails, f)

def signal_handler(sig, frame):
    """Обработчик сигнала прерывания"""
    global mail_connection
    if mail_connection:
        try:
            mail_connection.close()
            mail_connection.logout()
        except:
            pass
    print("\nПрограмма остановлена пользователем")
    sys.exit(0)

def get_ssl_context():
    """Создает и кэширует SSL контекст"""
    global ssl_context
    if ssl_context is None:
        ssl_context = ssl.create_default_context()
    return ssl_context

def get_mail_connection():
    """Создает или возвращает существующее соединение"""
    global mail_connection
    if mail_connection is None:
        try:
            mail_connection = imaplib.IMAP4_SSL(
                IMAP_SERVER, 
                IMAP_PORT, 
                ssl_context=get_ssl_context(),
                timeout=CONNECTION_TIMEOUT
            )
            mail_connection.login(EMAIL, PASSWORD)
            mail_connection.select("INBOX")
        except Exception as e:
            print(f"Ошибка подключения: {str(e)}")
            mail_connection = None
            raise
    return mail_connection

def decode_subject(subject):
    """Декодирует тему письма"""
    decoded_subject = ""
    for part, encoding in decode_header(subject):
        if isinstance(part, bytes):
            decoded_subject += part.decode(encoding or 'utf-8')
        else:
            decoded_subject += part
    return decoded_subject

def get_email_date(email_message):
    """Получает дату письма"""
    date_str = email_message["Date"]
    if not date_str:
        return None
    try:
        # Парсим дату из заголовка
        date_tuple = email.utils.parsedate_tz(date_str)
        if date_tuple:
            local_date = datetime.fromtimestamp(email.utils.mktime_tz(date_tuple))
            return local_date
    except:
        pass
    return None

def process_email():
    try:
        mail = get_mail_connection()
        if not mail:
            return False

        # Загружаем список обработанных писем
        processed_emails = load_processed_emails()

        # Поиск последнего письма от Space Station 14
        search_criteria = '(FROM "noreply@spacestation14.io" SUBJECT "Confirm your Space Station 14 account")'
        _, message_numbers = mail.search(None, search_criteria)
        
        if not message_numbers[0]:
            return False

        # Берем только последнее письмо
        last_message_num = message_numbers[0].split()[-1]
        
        try:
            # Получаем ID письма
            _, msg_data = mail.fetch(last_message_num, '(RFC822)')
            email_body = msg_data[0][1]
            email_message = email.message_from_bytes(email_body)
            message_id = email_message['Message-ID']

            # Проверяем, не было ли это письмо уже обработано
            if message_id in processed_emails:
                return False

            # Проверяем время получения письма
            email_date = get_email_date(email_message)
            if not email_date:
                return False

            # Проверяем, не старше ли письмо 5 минут
            time_diff = datetime.now() - email_date
            if time_diff.total_seconds() > MAX_EMAIL_AGE:
                return False

            # Проверка темы письма
            subject = decode_subject(email_message["Subject"])
            if subject != "Confirm your Space Station 14 account":
                return False

            # Получение содержимого письма
            for part in email_message.walk():
                if part.get_content_type() == "text/html":
                    html_content = part.get_payload(decode=True).decode()
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    # Поиск ссылки подтверждения
                    for link in soup.find_all('a'):
                        if 'confirm' in link.get('href', '').lower():
                            confirmation_url = link.get('href')
                            print(f"Найдена ссылка подтверждения: {confirmation_url}")
                            webbrowser.open(confirmation_url)
                            # Сохраняем ID обработанного письма
                            save_processed_email(message_id)
                            # Очищаем старые записи
                            cleanup_old_emails()
                            return True
        except Exception as e:
            print(f"Ошибка при обработке письма: {str(e)}")
            return False

        return False
    except Exception as e:
        print(f"Ошибка: {str(e)}")
        # При ошибке сбрасываем соединение
        global mail_connection
        if mail_connection:
            try:
                mail_connection.close()
                mail_connection.logout()
            except:
                pass
        mail_connection = None
        return False

def main():
    # Устанавливаем обработчик сигнала прерывания (Ctrl+C)
    signal.signal(signal.SIGINT, signal_handler)
    
    print("Запуск мониторинга писем...")
    print(f"Для остановки нажмите клавишу '{EXIT_KEY}' или Ctrl+C")
    
    check_count = 0
    while True:
        if keyboard.is_pressed(EXIT_KEY):
            print(f"\nНажата клавиша '{EXIT_KEY}'. Завершение работы...")
            break
            
        check_count += 1
        start_time = time.time()
        
        if process_email():
            print("Письмо обработано, ссылка открыта")
            
        elapsed_time = time.time() - start_time
        sleep_time = max(0, CHECK_INTERVAL - elapsed_time)
        
        # Разбиваем время ожидания на маленькие интервалы для проверки клавиши
        while sleep_time > 0:
            if keyboard.is_pressed(EXIT_KEY):
                print(f"\nНажата клавиша '{EXIT_KEY}'. Завершение работы...")
                break
                
            if sleep_time > 0.1:
                time.sleep(0.1)
                sleep_time -= 0.1
            else:
                time.sleep(sleep_time)
                sleep_time = 0
            print(f"Следующая проверка через {sleep_time:.1f}с", end='\r')
            
        if keyboard.is_pressed(EXIT_KEY):
            break

if __name__ == "__main__":
    main()
