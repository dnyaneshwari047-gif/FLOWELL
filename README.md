# 🌸 FloWell – Menstrual Health & Period Tracking System

**Understand Your Flow. Embrace Your Wellness.**

FloWell is a web-based menstrual health and wellness application designed to help users track their menstrual cycles, monitor symptoms and moods, and access useful menstrual health information.

It provides a simple and user-friendly platform to support menstrual health awareness and personal wellness tracking.

## 🌐 Live Demo

**Live Demo:** Coming Soon 🚀

Currently, FloWell runs locally on the developer's system.

**Local URL:** `http://127.0.0.1:5003`

*Note: The local URL is accessible only on the computer running the application.*

## ✨ Features

- **User Registration & Login:** Secure account creation and login with password hashing.
- **Dashboard:** Centralized access to all application modules.
- **Period Tracker:** Record menstrual cycle dates and estimate the next period.
- **Symptom Tracker:** Track common menstrual symptoms, pain levels and notes.
- **Mood Journal:** Record daily moods and personal journal notes.
- **Nutrition & Self-Care:** Explore nutrition and wellness suggestions.
- **Health Education:** Learn about menstrual health, cycle phases and hygiene.
- **FloBot Assistant:** Rule-based chatbot providing predefined menstrual health information.
- **Health Insights:** View cycle history, symptom frequency and mood summaries.
- **Reminders:** Create and view personal reminders.
- **My Profile:** View registered user information.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| HTML5 | Web page structure |
| CSS3 | Styling and responsive design |
| JavaScript | Frontend interactivity |
| Python | Backend programming |
| Flask | Web application framework |
| MongoDB | NoSQL database |
| PyMongo | MongoDB connectivity |
| Jinja2 | Dynamic HTML templates |

## 📁 Project Structure

```text
FLOWELL/
│
├── FloWell/
│   ├── app.py
│   ├── config.py
│   ├── .env
│   ├── .gitignore
│   │
│   ├── database/
│   │   ├── __init__.py
│   │   └── db.py
│   │
│   ├── templates/
│   │   ├── index.html
│   │   ├── register.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── tracker.html
│   │   ├── symptoms.html
│   │   ├── mood.html
│   │   ├── nutrition.html
│   │   ├── education.html
│   │   ├── floBot.html
│   │   ├── insights.html
│   │   ├── reminders.html
│   │   └── profile.html
│   │
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│
└── README.md
```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3
- MongoDB
- Git
- MongoDB Compass (optional)

### 1. Clone the Repository

```bash
git clone https://github.com/dnyaneshwari047-gif/FLOWELL.git
```

### 2. Navigate to the Application Folder

```bash
cd FLOWELL/FloWell
```

### 3. Create a Virtual Environment

```bash
python3 -m venv venv
```

### 4. Activate the Virtual Environment

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install Flask pymongo python-dotenv dnspython
```

### 6. Configure Environment Variables

Create a `.env` file in the application folder:

```env
MONGO_URI=mongodb://127.0.0.1:27017/
DB_NAME=flowell_db
SECRET_KEY=your_secret_key
```

### 7. Start MongoDB

Make sure your MongoDB server is running.

### 8. Run the Application

```bash
python app.py
```

### 9. Open in Browser

Visit:

`http://127.0.0.1:5003`

## 🗄️ Database Details

**Database Name:** `flowell_db`

FloWell uses MongoDB collections to organize application data.

| Collection | Description |
|---|---|
| users | Registered user information |
| cycles | Menstrual cycle records |
| symptoms | Symptom tracking entries |
| moods | Mood journal entries |
| journals | Journal-related records |
| reminders | User reminder records |

## 🔐 Security

- Passwords are stored using Werkzeug password hashing.
- Flask sessions are used for user authentication.
- Login-protected routes restrict unauthorized access.
- Environment variables are used for sensitive configuration.

**Security Note:** Never upload your `.env` file, passwords, secret keys or virtual environment to GitHub.

## 🎯 Project Objective

The main objective of FloWell is to promote menstrual health awareness by providing an accessible platform for period tracking, symptom monitoring, mood journaling and wellness education.

## 🚀 Future Enhancements

- Automatic period and medication notifications.
- Advanced cycle prediction and personalized insights.
- AI-powered health information assistant.
- Improved data visualization.
- Online deployment for public access.

## ⚠️ Disclaimer

FloWell is an educational and wellness tracking application. It does not provide medical diagnosis or replace professional medical advice.

## 👩‍💻 Project Information

**Project Name:** FloWell – Menstrual Health & Period Tracking System

**Project Type:** MCA Mini Project

**Developed By:** 1.Dnyaneshwari L Lokare
                  2.Sana H Shaikh
                  3.Pournima A Kadam

**GitHub Repository:** https://github.com/dnyaneshwari047-gif/FLOWELL

**Technology Stack:** Python, Flask, MongoDB, HTML, CSS and JavaScript.

---

🌸 **FloWell – Understand Your Flow. Embrace Your Wellness.**
