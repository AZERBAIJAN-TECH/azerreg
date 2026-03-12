# Autoreg REWRITE
```bash
# установка зависимостей
pip install -r requirements.txt

# использование
python main.py
```

## возможности:

- [X] полностью автономная регистрация
- [X] accounts.txt
- [X] user_emails.txt / processed_emails.json (не трогать я хуй знает что из них отвечает за юзнутые почты сук)
- [X] отдельные registrator.py и confirmer.py

## важно
перед использованием пропишите нужные вам данные от аккаунта в confirmer.py (16-19 строки) и registrator.py (119 & 120 строки). 

для совсем тупых, IMAP пароль это не пароль от вашей почты.

для автоматизации капчи установите куки [отсюда](https://dashboard.hcaptcha.com/signup?type=accessibility)
