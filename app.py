import sqlite3
from flask import Flask, render_template,request,redirect,url_for
import random
from datetime import datetime
from flask import session
from ai_model import check_image_authenticity
from werkzeug.utils import secure_filename
import os
from flask import send_from_directory
from flask_mail import Mail, Message
from predict import predict_category
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True

app.config["MAIL_USERNAME"] = os.getenv("EMAIL_ADDRESS")
app.config["MAIL_PASSWORD"] = os.getenv("EMAIL_PASSWORD")

mail = Mail(app)

app.secret_key = os.getenv("SECRET_KEY")

translations = { "en":
                { 
                    "welcome":"Welcome", 
                    "title":"Report your problems easily", 
                    "subtitle":"Helping Citizens Connect With Authorities Easily", 
                    "home":"Home", "report":"Report Issue",
                    "track":"Track", 
                    "login":"Login", 
                    "how":"How it works", 
                    "step1":"Describe the problem", 
                    "step2":"City Review", 
                    "step3":"Issue Resolved", 
                    "p": "Patholes", 
                    "g":"Garbage", 
                    "b":"Broken street light", 
                    "w":"Water Leakage", 
                    "t":"Traffic signal problems", 
                    "r":"Road Damage", 
                    "n":"Name", 
                    "e":"Email", 
                    "d":"Describe the Issue", 
                    "e":"Phone Number", 
                    "u":"Upload an image", 
                    "de":"Detect my Location", 
                    "s":"Submit", 
                    "c":"Common City Issue", 
                    "h":"Help make your city better", 
                    "y":"Your report can improve infrastructure and safety", 
                    "ci":"© 2026 City Complaint Portal" }, 
                    "hi":{ "welcome":"स्वागत है", "title":"अपनी समस्या आसानी से रिपोर्ट करें", "subtitle":"नागरिकों को अधिकारियों से जोड़ने में मदद", "home":"होम", "report":"समस्या रिपोर्ट करें", "track":"शिकायत ट्रैक करें", "login":"लॉगिन", "how":"यह कैसे काम करता है", "step1":"समस्या का वर्णन करें", "step2":"शहर समीक्षा", "step3":"समस्या हल", "p": "गड्ढे", "g": "कचरा", "b": "टूटी हुई स्ट्रीट लाइट", "w": "पानी का रिसाव", "t": "ट्रैफिक सिग्नल की समस्या", "r": "सड़क क्षति", "n":"नाम", "e":"ईमेल", "d":"समस्या का विवरण दें", "p":"फ़ोन नंबर", "u":"छवि अपलोड करें", "de":"मेरा स्थान पता करें", "s":"जमा करें", "c": "सामान्य शहर की समस्याएँ", "h": "अपने शहर को बेहतर बनाने में मदद करें", "y": "आपकी रिपोर्ट बुनियादी ढांचे और सुरक्षा में सुधार कर सकती है", "ci": "© 2026 सिटी कंप्लेंट पोर्टल" }, "pa":{ "welcome":"ਜੀ ਆਇਆਂ ਨੂੰ", "title":"ਆਪਣੀ ਸਮੱਸਿਆ ਆਸਾਨੀ ਨਾਲ ਰਿਪੋਰਟ ਕਰੋ", "subtitle":"ਨਾਗਰਿਕਾਂ ਨੂੰ ਅਧਿਕਾਰੀਆਂ ਨਾਲ ਜੋੜਨਾ", "home":"ਹੋਮ", "report":"ਸਮੱਸਿਆ ਰਿਪੋਰਟ ਕਰੋ", "track":"ਸ਼ਿਕਾਇਤ ਟ੍ਰੈਕ ਕਰੋ", "login":"ਲਾਗਿਨ", "how":"ਇਹ ਕਿਵੇਂ ਕੰਮ ਕਰਦਾ ਹੈ", "step1":"ਸਮੱਸਿਆ ਦਾ ਵੇਰਵਾ ਦਿਓ", "step2":"ਸ਼ਹਿਰ ਸਮੀਖਿਆ", "step3":"ਮਸਲਾ ਹੱਲ", "p": "ਖੱਡੇ", "g": "ਕੂੜਾ", "b": "ਟੁੱਟੀ ਹੋਈ ਸਟ੍ਰੀਟ ਲਾਈਟ", "w": "ਪਾਣੀ ਦੀ ਲੀਕੇਜ", "t": "ਟ੍ਰੈਫਿਕ ਸਿਗਨਲ ਦੀ ਸਮੱਸਿਆ", "r": "ਸੜਕ ਦਾ ਨੁਕਸਾਨ", "n":"ਨਾਮ", "e":"ਈਮੇਲ", "d":"ਸਮੱਸਿਆ ਦਾ ਵੇਰਵਾ ਦਿਓ", "p":"ਫੋਨ ਨੰਬਰ", "u":"ਤਸਵੀਰ ਅਪਲੋਡ ਕਰੋ", "de":"ਮੇਰਾ ਟਿਕਾਣਾ ਪਤਾ ਕਰੋ", "s":"ਜਮ੍ਹਾਂ ਕਰੋ", "c": "ਆਮ ਸ਼ਹਿਰੀ ਸਮੱਸਿਆਵਾਂ", "h": "ਆਪਣੇ ਸ਼ਹਿਰ ਨੂੰ ਬਿਹਤਰ ਬਣਾਉਣ ਵਿੱਚ ਮਦਦ ਕਰੋ", "y": "ਤੁਹਾਡੀ ਰਿਪੋਰਟ ਢਾਂਚਾ ਅਤੇ ਸੁਰੱਖਿਆ ਨੂੰ ਸੁਧਾਰ ਸਕਦੀ ਹੈ", "ci": "© 2026 ਸਿਟੀ ਸ਼ਿਕਾਇਤ ਪੋਰਟਲ" } }

priority_map = {
    "Pothole": "High",
    "Road Damage": "High",
    "Water Leakage": "High",
    "Garbage Collection": "Medium",
    "Drainage": "Medium",
    "Sewage Overflow": "Critical",
    "Open Manhole": "Critical",
    "Tree Fallen": "Critical",
    "Street Light": "Low",
    "Traffic Signal": "Medium",
    "Broken Footpath": "Medium",
    "Public Toilet": "Low",
    "Illegal Dumping": "Medium",
    "Encroachment": "Low",
    "Stray Animals": "Medium"
}

@app.route("/")
def home():
    lang = session.get("lang") or "en"
    return render_template("index.html",text=translations[lang])

@app.route("/report")
def report():
    issue = request.args.get("issue")
    lang = session.get("lang") or "en"

    return render_template(
        "report.html",
        text=translations[lang],
        issue=issue
    )
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory('uploads', filename) 

if not os.path.exists("uploads"):
    os.makedirs("uploads")
    
@app.route("/submit", methods=["POST"])
def submit():
    print("=================================")
    print("INSIDE SUBMIT")
    print(request.form)
    print(request.files)
    print("=================================")

    name = request.form.get("fname")
    email = request.form.get("email")
    issue = request.form.get("issue")

    description = request.form.get("description")
    # or request.form.get("texts")
    print(request.form)
    print(description)
    try:
     category, confidence = predict_category(description)
     print(category)
     print(confidence)

    except Exception as e:
     print("ERROR:", e)
    priority = priority_map[category]
    issue = category
    # text = text.lower()
    print("Description :", description)
    print("Category    :", category)
    print("Confidence  :", confidence)
    print("Priority    :", priority)
    latitude = request.form.get("latitude")
    longitude = request.form.get("longitude")
    address = request.form.get("address")

    image = request.files.get("image")
    path = None
    filename = None
    authenticity = "No image uploaded"

    if image and image.filename != "":
      filename = secure_filename(image.filename).lower()
      path = os.path.join("uploads", filename)
      image.save(path)

      print("Saved image:", path)

    # AI Image Authenticity Detection
    if path:
     authenticity = check_image_authenticity(path)
    else:
     authenticity = "No image uploaded"
    print("Image authenticity:", authenticity)

    # AI Complaint Classification
    # if not issue or issue == "Other":
    #     issue = predict_issue(description)

    # # AI Priority Detection
    # priority = detect_priority(description)

    re_id = f"SC-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000,9999)}"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print("Image saved as:", filename)
    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("""
INSERT INTO reports(
report_id,
name,
email,
issue,
description,
latitude,
longitude,
address,
status,
priority,
confidence,
image_path,
timestamp
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
(
    re_id,
    name,
    email,
    issue,
    description,
    latitude,
    longitude,
    address,
    "Pending",
    priority,
    confidence,
    filename,
    timestamp
))

    conn.commit()
    conn.close()

    lang = session.get("lang","en")
    msg = Message(
    subject="Complaint Registered",
    sender=app.config['MAIL_USERNAME'],
    recipients=[email]
)

    msg.body = f"""
    Hello {name},

    Your complaint has been successfully registered.

    Report ID: {re_id}
    Issue: {issue}
    Priority: {priority}
    Status: Pending

    You can track it using the report ID.
    
    Smart City Complaint Portal
    """
    print("Before sending OTP email...")
    try:
     mail.send(msg)
     email_status = "Email sent successfully."
    except Exception:
     email_status = "Complaint submitted successfully, but confirmation email could not be sent."

    return render_template(
        "index.html",
    report_id=re_id,
    text=translations[lang],
    issue=issue,
    image_status=authenticity,
    email_status=email_status
    )

@app.route("/track", methods=["GET","POST"])
def track():

    report = None

    if request.method == "POST":

        report_id = request.form["report_id"]

        conn = sqlite3.connect("reports.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM reports WHERE report_id=?",
            (report_id,)
        )

        report = cursor.fetchone()

        conn.close()

    return render_template("track.html", report=report)

@app.route("/set-language/<lang>")
def set_language(lang):
    session["lang"] = lang
    return redirect(url_for("home"))

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("reports.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admins WHERE username=? AND password=?",
            (username,password)
        )

        admin = cursor.fetchone()

        conn.close()

        if admin:
            session["admin"] = username
            return redirect(url_for("admin_dashboard"))

        else:
            return "Invalid username or password"

    return render_template("admin_login.html")
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():

  if "admin" not in session:
        return redirect(url_for("admin_login"))

  conn = sqlite3.connect("reports.db")
  cursor = conn.cursor()

  cursor.execute("SELECT * FROM reports")
  reports = cursor.fetchall()

  cursor.execute("SELECT COUNT(*) FROM reports")
  total_reports = cursor.fetchone()[0]

  cursor.execute(
        "SELECT COUNT(*) FROM reports WHERE status='Pending'"
    )
  pending_reports = cursor.fetchone()[0]

  cursor.execute(
        "SELECT COUNT(*) FROM reports WHERE status='Resolved'"
    )
  resolved_reports = cursor.fetchone()[0]

  cursor.execute(
        "SELECT COUNT(*) FROM reports WHERE priority='Critical'"
    )
  critical_reports = cursor.fetchone()[0]

  conn.close()

  return render_template(
        "admin.html",
        reports=reports,
        total_reports=total_reports,
        pending_reports=pending_reports,
        resolved_reports=resolved_reports,
        critical_reports=critical_reports
    )

@app.route("/admin/all")
def admin_all():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reports")
    reports = cursor.fetchall()

    conn.close()

    return render_template("admin.html", reports=reports)

@app.route("/admin/pending")
def admin_pending():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reports WHERE status='Pending'")
    reports = cursor.fetchall()

    conn.close()

    return render_template("admin.html", reports=reports)

@app.route("/admin/resolved")
def admin_resolved():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM reports WHERE status='Resolved'")
    reports = cursor.fetchall()

    conn.close()

    return render_template("admin.html", reports=reports)

@app.route("/admin/logout")
def admin_logout():

    session.pop("admin", None)

    return redirect(url_for("admin_login"))

@app.route("/admin/resolve/<report_id>", methods=["POST"])
def resolve_issue(report_id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect("reports.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE reports SET status='Resolved' WHERE report_id=?",
        (report_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin_dashboard"))

@app.route("/admin/send-message", methods=["POST"])
def send_message():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    email = request.form["email"]
    message_text = request.form["message"]

    msg = Message(
        subject="City Complaint Update",
        sender=app.config['MAIL_USERNAME'],
        recipients=[email]
    )

    msg.body = message_text

    print("Before sending OTP email...")

    try:
     mail.send(msg)
    except Exception as e:
     print(e)
 
    return redirect(url_for("admin_dashboard"))

@app.route("/login", methods=["GET","POST"])
def login():

    step = "email"

    if request.method == "POST":

        # STEP 1 → Send OTP
        if "send_otp" in request.form:

            email = request.form["email"]

            otp = random.randint(100000,999999)

            session["otp"] = str(otp)
            session["email"] = email

            msg = Message(
                subject="Your Smart City Login OTP",
                sender=app.config['MAIL_USERNAME'],
                recipients=[email]
            )

            msg.body = f"Your OTP for Smart City login is {otp}"
            print("Before sending OTP email...")

            try:
             mail.send(msg)
             step = "otp"
             return render_template("login.html", step=step, email=email)

            except Exception as e:
               print(e)
               return render_template(
                     "login.html",
                      step="email",
                      error="No internet connection. Unable to send OTP."
    )

            # step = "otp"

            # return render_template("login.html", step=step, email=email)

        # STEP 2 → Verify OTP
        if "verify_otp" in request.form:

            user_otp = request.form["otp"]

            if user_otp == session.get("otp"):

                session["user"] = session.get("email")

                return redirect(url_for("home"))

            else:

                step = "otp"

                return render_template(
                    "login.html",
                    step=step,
                    email=session.get("email"),
                    error="Invalid OTP"
                )

    return render_template("login.html", step=step)

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))

@app.route("/review")
def review():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("review.html")

if __name__ == "__main__":
    print("Starting Flask server...")
    app.run(host="0.0.0.0", port=5000)