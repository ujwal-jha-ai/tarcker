# 🌿 Fulora — Modern Expense Tracker

Fulora is a clean, elegant, and secure web-based expense tracker built with Python and Flask. It helps users manage their daily finances, track spending by category, and maintain secure account authentication.

---

## ✨ Features

- **Secure Authentication**: User registration, login, logout, and password recovery via secure token generation and email delivery.
- **Expense Management**: Add, view, and organize daily expenses categorized by Bills, Food, Health, Transport, and more.
- **Modern Aesthetic UI**: Designed with a warm, minimalist color palette, custom CSS variables, and responsive layout.
- **Legal & Privacy**: Built-in Terms of Service and Privacy Policy pages.

---

## 🛠️ Tech Stack

- **Backend**: Python, Flask, PyJWT (secure tokens)
- **Database**: SQLite
- **Frontend**: HTML5, Jinja2 Templates, Vanilla CSS, JavaScript
- **Security**: Werkzeug Security (password hashing), Flask-Mail

---

## 🚀 Getting Started Locally

Follow these steps to run Fulora on your local machine:

### 1. Clone the repository
```bash
git clone https://github.com/ujwal-jha-ai/tarcker.git
cd expense-tracker
```

### 2. Create a virtual environment & activate it
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install flask python-dotenv itsdangerous flask-mail
```

### 4. Set up your environment variables
Create a `.env` file in the root directory and configure your credentials:
```env
FLASK_SECRET_KEY=your_super_secret_key_here
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=465
MAIL_USE_TLS=False
MAIL_USE_SSL=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_email_app_password
```

### 5. Initialize the database and run the app
```bash
flask init-db
python app.py
```

Open your browser and navigate to `http://127.0.0.1:5001`.

---

## 📄 License
This project is open-source and available under the [MIT License](LICENSE).
