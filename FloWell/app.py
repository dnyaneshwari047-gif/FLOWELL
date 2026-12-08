
from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone, timezone, date, timedelta
from functools import wraps
from bson import ObjectId
from config import Config
from database.db import db, test_connection, create_indexes


# -----------------------------------
# 1. FLASK APPLICATION CONFIGURATION
# -----------------------------------

app = Flask(__name__)
app.config.from_object(Config)

# Session security
if not app.config.get("SECRET_KEY"):
    raise RuntimeError("SECRET_KEY is missing from your .env file")


# -----------------------------------
# 2. DATABASE INITIALIZATION
# -----------------------------------

try:
    test_connection()
    create_indexes()
    print("MongoDB Connected Successfully!")
    print("FloWell Database Initialized!")

except Exception as e:
    print("Database Connection Failed:", e)


# -----------------------------------
# 3. LOGIN PROTECTION
# -----------------------------------

def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "error")
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# -----------------------------------
# 4. HOME PAGE
# -----------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -----------------------------------
# 5. USER REGISTRATION
# -----------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for("register"))

        if db.users.find_one({"email": email}):
            flash("Email already registered. Please login.", "error")
            return redirect(url_for("login"))

        user = {
            "name": name,
            "email": email,
            "password_hash": generate_password_hash(password),
            "created_at": datetime.now(timezone.utc)
        }

        try:
            db.users.insert_one(user)
        except Exception as e:
            print("Registration error:", e)
            flash("Unable to create account. Please try again.", "error")
            return redirect(url_for("register"))

        flash("Account created successfully! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# -----------------------------------
# 6. USER LOGIN
# -----------------------------------


@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("home"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = db.users.find_one({"email": email})

        if user and check_password_hash(user["password_hash"], password):

            session.clear()
            session["user_id"] = str(user["_id"])
            session["user_name"] = user["name"]

            flash("Welcome back, " + user["name"] + "!", "success")
            return redirect(url_for("home"))

        flash("Invalid email or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


# -----------------------------------
# 7. USER LOGOUT
# -----------------------------------

@app.route("/logout")
@login_required
def logout():

    session.clear()
    flash("You have been logged out.", "success")

    return redirect(url_for("login"))


# -----------------------------------
# 8. MAIN DASHBOARD
# -----------------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "dashboard.html",
        user_name=session.get("user_name")
    )



# -----------------------------------
# 9. PERIOD TRACKER
# -----------------------------------

@app.route("/tracker", methods=["GET", "POST"])
@login_required
def tracker():

    user_id = session["user_id"]

    # Save period details
    if request.method == "POST":

        start_date_input = request.form.get("start_date", "")
        end_date_input = request.form.get("end_date", "")
        cycle_length_input = request.form.get("cycle_length", "28")

        try:
            start_date = date.fromisoformat(start_date_input)
            cycle_length = int(cycle_length_input)

            end_date = (
                date.fromisoformat(end_date_input)
                if end_date_input else None
            )

            if start_date > date.today():
                flash("Start date cannot be in the future.", "error")
                return redirect(url_for("tracker"))

            if end_date and end_date > date.today():
                flash("End date cannot be in the future.", "error")
                return redirect(url_for("tracker"))

            if end_date and end_date < start_date:
                flash("End date cannot be before start date.", "error")
                return redirect(url_for("tracker"))

            if not 21 <= cycle_length <= 45:
                flash("Cycle length must be between 21 and 45 days.", "error")
                return redirect(url_for("tracker"))

        except (ValueError, TypeError):
            flash("Please enter valid dates and cycle length.", "error")
            return redirect(url_for("tracker"))

        # Prevent duplicate period entries
        start_datetime = datetime.combine(
            start_date, datetime.min.time(), tzinfo=timezone.utc
        )

        existing_cycle = db.cycles.find_one({
            "user_id": user_id,
            "start_date": start_datetime
        })

        if existing_cycle:
            flash("This period start date is already recorded.", "error")
            return redirect(url_for("tracker"))

        end_datetime = (
            datetime.combine(
                end_date, datetime.min.time(), tzinfo=timezone.utc
            )
            if end_date else None
        )

        cycle_record = {
            "user_id": user_id,
            "start_date": start_datetime,
            "end_date": end_datetime,
            "cycle_length": cycle_length,
            "created_at": datetime.now(timezone.utc)
        }

        db.cycles.insert_one(cycle_record)

        flash("Your period details have been saved!", "success")
        return redirect(url_for("tracker"))

    # Fetch only the logged-in user's cycle history
    cycles = list(
        db.cycles.find({"user_id": user_id})
        .sort("start_date", -1)
        .limit(12)
    )

    # Calculate estimated next period
    estimated_next_period = None
    cycle_length = 28

    if cycles:
        latest_cycle = cycles[0]
        cycle_length = latest_cycle.get("cycle_length", 28)

        latest_start_date = latest_cycle["start_date"].date()

        estimated_next_period = (
            latest_start_date + timedelta(days=cycle_length)
        )

    return render_template(
        "tracker.html",
        cycles=cycles,
        estimated_next_period=estimated_next_period,
        cycle_length=cycle_length
    )
#---------------------------
#10.symptoms
#---------------------------


@app.route("/symptoms", methods=["GET", "POST"])
@login_required
def symptoms():

    user_id = session["user_id"]

    available_symptoms = [
        "Cramps",
        "Headache",
        "Bloating",
        "Fatigue",
        "Back Pain",
        "Breast Tenderness",
        "Nausea",
        "Acne",
        "Mood Swings",
        "Food Cravings"
    ]

    if request.method == "POST":

        selected_symptoms = request.form.getlist("symptoms")
        pain_level_input = request.form.get("pain_level", "0")
        symptom_date_input = request.form.get("symptom_date", "")
        notes = request.form.get("notes", "").strip()

        # Validate selected symptoms
        if not selected_symptoms:
            flash("Please select at least one symptom.", "error")
            return redirect(url_for("symptoms"))

        if any(item not in available_symptoms for item in selected_symptoms):
            flash("Invalid symptom selection.", "error")
            return redirect(url_for("symptoms"))

        try:
            pain_level = int(pain_level_input)
            symptom_date = date.fromisoformat(symptom_date_input)

            if not 0 <= pain_level <= 10:
                raise ValueError

            if symptom_date > date.today():
                flash("Symptom date cannot be in the future.", "error")
                return redirect(url_for("symptoms"))

        except (ValueError, TypeError):
            flash("Please enter valid symptom details.", "error")
            return redirect(url_for("symptoms"))

        symptom_record = {
            "user_id": user_id,
            "symptoms": selected_symptoms,
            "pain_level": pain_level,
            "date": datetime.combine(
                symptom_date,
                datetime.min.time(),
                tzinfo=timezone.utc
            ),
            "notes": notes,
            "created_at": datetime.now(timezone.utc)
        }

        db.symptoms.insert_one(symptom_record)

        flash("Your symptom record has been saved!", "success")
        return redirect(url_for("symptoms"))

    # Fetch symptom history for the logged-in user
    symptom_history = list(
        db.symptoms.find({"user_id": user_id})
        .sort("date", -1)
        .limit(20)
    )

    return render_template(
        "symptoms.html",
        available_symptoms=available_symptoms,
        symptom_history=symptom_history,
        today_date=date.today().isoformat()
    )



# -----------------------------------
# 11. MOOD TRACKER
# -----------------------------------


@app.route("/mood", methods=["GET", "POST"])
@login_required
def mood():

    user_id = session["user_id"]

    available_moods = [
        "Happy",
        "Calm",
        "Loved",
        "Energetic",
        "Sad",
        "Anxious",
        "Stressed",
        "Irritated",
        "Tired",
        "Confused"
    ]

    if request.method == "POST":

        selected_mood = request.form.get("mood", "")
        mood_date_input = request.form.get("mood_date", "")
        journal_note = request.form.get("journal_note", "").strip()

        if selected_mood not in available_moods:
            flash("Please select a valid mood.", "error")
            return redirect(url_for("mood"))

        try:
            mood_date = date.fromisoformat(mood_date_input)

            if mood_date > date.today():
                flash("Mood date cannot be in the future.", "error")
                return redirect(url_for("mood"))

        except (ValueError, TypeError):
            flash("Please enter a valid date.", "error")
            return redirect(url_for("mood"))

        mood_record = {
            "user_id": user_id,
            "mood": selected_mood,
            "date": datetime.combine(
                mood_date,
                datetime.min.time(),
                tzinfo=timezone.utc
            ),
            "journal_note": journal_note,
            "created_at": datetime.now(timezone.utc)
        }

        db.moods.insert_one(mood_record)

        flash("Your mood has been saved successfully!", "success")
        return redirect(url_for("mood"))

    # Fetch mood history for the logged-in user
    mood_history = list(
        db.moods.find({"user_id": user_id})
        .sort("date", -1)
        .limit(20)
    )

    return render_template(
        "mood.html",
        available_moods=available_moods,
        mood_history=mood_history,
        today_date=date.today().isoformat()
    )


# -----------------------------------
# 12. FOOD AND NUTRITION
# -----------------------------------

@app.route("/nutrition")
@login_required
def nutrition():

    return render_template("nutrition.html")


# -----------------------------------
# 13. MENSTRUAL HEALTH EDUCATION
# -----------------------------------

@app.route("/education")
@login_required
def education():

    return render_template("education.html")


# -----------------------------------
# 14. FLO BOT
# -----------------------------------


@app.route("/flobot", methods=["GET", "POST"])
@login_required
def flobot():

    # Handle chatbot questions
    if request.method == "POST":

        data = request.get_json(silent=True) or {}
        message = data.get("message", "").strip().lower()

        if not message:
            return jsonify({"reply": "Please type a question first! 💗"})

        # 1. Menstrual Cycle
        if any(word in message for word in ["menstrual cycle", "period cycle", "cycle mean"]):
            reply = (
                "A menstrual cycle is the natural monthly process "
                "in which the body prepares for a possible pregnancy. "
                "It is counted from the first day of one period to "
                "the first day of the next period. 🌸"
            )

        # 2. Cycle Phases
        elif any(word in message for word in ["cycle phase", "four phase", "phases of period"]):
            reply = (
                "The menstrual cycle has four phases:\n"
                "1. Menstrual Phase – Period bleeding occurs.\n"
                "2. Follicular Phase – An egg develops.\n"
                "3. Ovulation Phase – An egg is released.\n"
                "4. Luteal Phase – The body prepares for the next period. 🌷"
            )

        # 3. Period Cramps
        elif any(word in message for word in ["cramp", "period pain", "stomach pain"]):
            reply = (
                "Period cramps happen when the uterus contracts "
                "to shed its lining. A warm heating pad, gentle "
                "movement and rest may help. If pain is severe or "
                "affects daily activities, consult a healthcare professional. 💗"
            )

        # 4. PMS
        elif any(word in message for word in ["pms", "premenstrual", "before period"]):
            reply = (
                "PMS stands for Premenstrual Syndrome. It refers "
                "to physical and emotional symptoms that some "
                "people experience before their period, such as "
                "bloating, mood changes, headaches and tiredness."
            )

        # 5. Period Hygiene
        elif any(word in message for word in ["hygiene", "sanitary pad", "tampon", "menstrual cup"]):
            reply = (
                "Good menstrual hygiene is important! Change pads "
                "regularly, generally every 4–6 hours or sooner "
                "when needed. Follow product instructions for tampons "
                "and menstrual cups. Wash the external genital area "
                "gently with clean water. 🌸"
            )

        # 6. Irregular Periods
        elif any(word in message for word in ["irregular", "late period", "missed period", "delayed period"]):
            reply = (
                "Periods can sometimes be early or late due to "
                "stress, lifestyle changes, hormonal changes and "
                "other factors. If irregularity continues, periods "
                "stop unexpectedly, or pregnancy is possible, "
                "consider consulting a healthcare professional."
            )

        # 7. Nutrition
        elif any(word in message for word in ["food", "eat", "nutrition", "diet"]):
            reply = (
                "Try including balanced meals with fruits, vegetables, "
                "whole grains, lentils, nuts and protein-rich foods. "
                "Iron-rich foods can also be helpful during menstruation. "
                "Stay hydrated! 🥗"
            )

        # 8. Hydration
        elif any(word in message for word in ["water", "hydration", "drink"]):
            reply = (
                "Drinking enough water throughout the day supports "
                "overall health. You can also include water-rich foods "
                "like cucumber, watermelon and oranges. 💧"
            )

        # 9. Self-care
        elif any(word in message for word in ["self care", "self-care", "relax", "tired"]):
            reply = (
                "Take some time for yourself! Get enough sleep, "
                "eat balanced meals, stay hydrated and try gentle "
                "movement if comfortable. Remember to listen to your body. 💗"
            )

        # 10. Symptoms
        elif any(word in message for word in ["symptom", "bloating", "headache", "fatigue"]):
            reply = (
                "Common menstrual symptoms can include cramps, "
                "bloating, headaches, fatigue, breast tenderness "
                "and mood changes. Everyone experiences periods "
                "differently. 🌷"
            )

        # 11. Greeting
        elif any(word in message for word in ["hello", "hi", "hey"]):
            reply = (
                "Hey there! 💗 Welcome to FloBot. "
                "You can ask me about periods, menstrual cycle phases, "
                "symptoms, hygiene, nutrition or self-care!"
            )

        # 12. Thank You
        elif "thank" in message:
            reply = (
                "You're always welcome! 💗 Take care of yourself "
                "and remember that your health matters."
            )

        # Default Response
        else:
            reply = (
                "I'm still learning! 🌸 I can help with questions "
                "about menstrual cycles, period cramps, PMS, period "
                "hygiene, nutrition, symptoms and self-care. "
                "Try asking me about one of these topics."
            )

        return jsonify({"reply": reply})

    # Display chatbot page
    return render_template("floBot.html")


# -----------------------------------
# 15. INSIGHTS AND REPORTS
# -----------------------------------

@app.route("/insights")
@login_required
def insights():

    user_id = session["user_id"]

    # -----------------------------------
    # 1. FETCH CYCLE RECORDS
    # -----------------------------------

    cycles = list(
        db.cycles.find({"user_id": user_id}).sort("start_date", -1)
    )

    cycle_lengths = [
        record.get("cycle_length", 28)
        for record in cycles
        if record.get("cycle_length")
    ]

    average_cycle_length = (
        round(sum(cycle_lengths) / len(cycle_lengths), 1)
        if cycle_lengths else None
    )

    total_cycles = len(cycles)

    # -----------------------------------
    # 2. FETCH SYMPTOM RECORDS
    # -----------------------------------

    symptoms = list(
        db.symptoms.find({"user_id": user_id}).sort("date", -1)
    )

    symptom_frequency = {}

    for record in symptoms:
        for symptom in record.get("symptoms", []):
            symptom_frequency[symptom] = (
                symptom_frequency.get(symptom, 0) + 1
            )

    sorted_symptoms = sorted(
        symptom_frequency.items(),
        key=lambda item: item[1],
        reverse=True
    )

    total_symptom_entries = len(symptoms)

    # -----------------------------------
    # 3. FETCH MOOD RECORDS
    # -----------------------------------

    moods = list(
        db.moods.find({"user_id": user_id}).sort("date", -1)
    )

    mood_summary = {}

    for record in moods:
        mood = record.get("mood")

        if mood:
            mood_summary[mood] = mood_summary.get(mood, 0) + 1

    sorted_moods = sorted(
        mood_summary.items(),
        key=lambda item: item[1],
        reverse=True
    )

    total_mood_entries = len(moods)

    # -----------------------------------
    # 4. RENDER INSIGHTS PAGE
    # -----------------------------------

    return render_template(
        "insights.html",
        cycles=cycles,
        total_cycles=total_cycles,
        average_cycle_length=average_cycle_length,
        symptom_frequency=sorted_symptoms,
        total_symptom_entries=total_symptom_entries,
        mood_summary=sorted_moods,
        total_mood_entries=total_mood_entries
    )

# -----------------------------------
# 16. REMINDERS AND NOTIFICATIONS
# -----------------------------------

@app.route("/reminders", methods=["GET", "POST"])
@login_required
def reminders():

    user_id = session["user_id"]

    if request.method == "POST":

        reminder_title = request.form.get("reminder_title", "").strip()
        reminder_type = request.form.get("reminder_type", "").strip()
        reminder_date = request.form.get("reminder_date", "")
        reminder_note = request.form.get("reminder_note", "").strip()

        if not reminder_title or not reminder_type or not reminder_date:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("reminders"))

        try:
            parsed_date = datetime.strptime(
                reminder_date, "%Y-%m-%d"
            ).date()

            if parsed_date < date.today():
                flash("Please select today or a future date.", "error")
                return redirect(url_for("reminders"))

            db.reminders.insert_one({
                "user_id": user_id,
                "reminder_title": reminder_title,
                "reminder_type": reminder_type,
                "reminder_date": datetime.combine(
                    parsed_date,
                    datetime.min.time(),
                    tzinfo=timezone.utc
                ),
                "reminder_note": reminder_note,
                "created_at": datetime.now(timezone.utc)
            })

            flash("Reminder added successfully!", "success")
            return redirect(url_for("reminders"))

        except ValueError:
            flash("Invalid reminder date.", "error")
            return redirect(url_for("reminders"))

    reminder_list = list(
        db.reminders.find({"user_id": user_id}).sort("reminder_date", 1)
    )

    return render_template(
    "reminders.html",
    reminders=reminder_list,
    today=date.today().isoformat()
)



# -----------------------------------
# 16. USER PROFILE
# -----------------------------------

@app.route("/profile")
@login_required
def profile():

    user = db.users.find_one(
        {"_id": __import__("bson").ObjectId(session["user_id"])},
        {"password_hash": 0}
    )

    if user is None:
        session.clear()
        flash("Please login again.", "error")
        return redirect(url_for("login"))

    return render_template("profile.html", user=user)


# -----------------------------------
# 17. DATABASE CONNECTION TEST
# -----------------------------------

@app.route("/db-test")
def db_test():

    try:
        test_connection()
        return "FloWell MongoDB Connection Successful!"

    except Exception:
        return "Database Connection Failed!", 500


# -----------------------------------
# 18. APPLICATION START
# -----------------------------------

if __name__ == "__main__":
    app.run(debug=True, port=5003)
