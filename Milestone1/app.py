"""
Infosys Springboard 7.0 - Milestone 1
User Authentication Module: Streamlit + JWT + Gmail OTP

Run this inside Google Colab via the launcher snippet (see colab_launch.py),
or locally with: streamlit run app.py

Secrets required (Colab Secrets, or environment variables if run locally):
    JWT_SECRET       - any long random string
    NGROK_AUTHTOKEN  - used only by the launcher, not this file
    EMAIL_PASSWORD   - Gmail App Password (16 chars, no spaces)
    EMAIL_ADDRESS    - the Gmail address that sends OTP emails
"""

import streamlit as st
import jwt
import re
import json
import os
import hashlib
import hmac
import time
import random
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta, timezone

# --------------------------------------------------------------------------
# Secrets — reads from Colab Secrets when available, else from env vars
# --------------------------------------------------------------------------
def get_secret(name):
    return os.environ.get(name)

JWT_SECRET = get_secret("JWT_SECRET") or "dev-only-fallback-secret-change-me"
EMAIL_ADDRESS = get_secret("EMAIL_ADDRESS")
EMAIL_PASSWORD = get_secret("EMAIL_PASSWORD")

USERS_FILE = "users.json"

# Admin login is hardcoded per the spec (not a signup account).
# CHANGE THIS before submitting / deploying anywhere public.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin@123"

SECURITY_QUESTIONS = [
    "What is your favorite book?",
    "What was the name of your first pet?",
    "What city were you born in?",
    "What is your mother's maiden name?",
]

# --------------------------------------------------------------------------
# Simple JSON "database" of users
# --------------------------------------------------------------------------
def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}


def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


# --------------------------------------------------------------------------
# Password / answer hashing (PBKDF2, no plaintext ever stored)
# --------------------------------------------------------------------------
def hash_value(value, salt=None):
    if salt is None:
        salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", value.encode(), bytes.fromhex(salt), 100_000).hex()
    return f"{salt}${digest}"


def verify_value(value, stored):
    salt, digest = stored.split("$")
    check = hashlib.pbkdf2_hmac("sha256", value.encode(), bytes.fromhex(salt), 100_000).hex()
    return hmac.compare_digest(check, digest)


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------
def is_valid_email(email: str) -> bool:
    """At least 2 letters before @, 2 letters between @ and the final dot,
    and 2 letters after the final dot (e.g. ab@cd.ef)."""
    if "@" not in email:
        return False
    local, _, domain = email.partition("@")
    if len(local) < 2 or not local[:2].isalpha():
        return False
    if "." not in domain:
        return False
    domain_main, _, tld = domain.rpartition(".")
    if len(domain_main) < 2 or not domain_main[:2].isalpha():
        return False
    if len(tld) < 2 or not tld.isalpha():
        return False
    return True


def is_valid_password(password: str):
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one number."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=~`\[\];']", password):
        return False, "Password must contain at least one special symbol."
    return True, ""


# --------------------------------------------------------------------------
# JWT session handling
# --------------------------------------------------------------------------
def create_jwt(identity: str) -> str:
    payload = {
        "sub": identity,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=2),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")


def verify_jwt(token: str):
    try:
        return jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


# --------------------------------------------------------------------------
# OTP email (Gmail SMTP via App Password)
# --------------------------------------------------------------------------
def generate_otp() -> str:
    return str(random.randint(100000, 999999))


def send_otp_email(to_email: str, otp: str):
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        raise RuntimeError("EMAIL_ADDRESS / EMAIL_PASSWORD secret is missing.")
    msg = MIMEText(f"Your OTP for password reset is: {otp}\nThis code expires in 5 minutes.")
    msg["Subject"] = "Your Password Reset OTP"
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email
    with smtplib.SMTP("smtp.gmail.com", 587) as server:
        server.starttls()
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())


# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
def init_state():
    defaults = {"page": "login", "jwt_token": None, "otp_store": {}}
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()
users = load_users()

st.set_page_config(page_title="Infosys Auth Module", page_icon="🔐")

# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------
def login_page():
    st.title("🔐 Login")
    identifier = st.text_input("Username or Email")
    password = st.text_input("Password", type="password")

    if st.button("Login", use_container_width=True):
        if not identifier or not password:
            st.error("Both fields are required.")
            return

        matched_username, matched_data = None, None
        for uname, data in users.items():
            if uname == identifier or data.get("email") == identifier:
                matched_username, matched_data = uname, data
                break

        # Generic error — never reveal which field was wrong.
        if matched_data and verify_value(password, matched_data["password_hash"]):
            st.session_state.jwt_token = create_jwt(matched_username)
            st.session_state.page = "dashboard"
            st.rerun()
        else:
            st.error("Invalid username/email or password.")

    st.divider()
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Create an account", use_container_width=True):
            st.session_state.page = "signup"
            st.rerun()
    with col2:
        if st.button("Forgot password?", use_container_width=True):
            st.session_state.page = "forgot"
            st.rerun()

    with st.expander("Admin login"):
        admin_user = st.text_input("Admin Username", key="admin_user")
        admin_pass = st.text_input("Admin Password", type="password", key="admin_pass")
        if st.button("Admin Login"):
            if admin_user == ADMIN_USERNAME and admin_pass == ADMIN_PASSWORD:
                st.session_state.page = "admin"
                st.rerun()
            else:
                st.error("Invalid admin credentials.")


def signup_page():
    st.title("📝 Sign Up")
    username = st.text_input("Username")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")
    question = st.selectbox("Security Question", SECURITY_QUESTIONS)
    answer = st.text_input("Security Answer")

    if st.button("Sign Up", use_container_width=True):
        if not all([username, email, password, confirm_password, question, answer]):
            st.error("All fields are mandatory.")
            return
        if username in users:
            st.error("That username is already taken. Please choose another.")
            return
        if not is_valid_email(email):
            st.error("Please enter a valid email address (e.g. ab@cd.ef).")
            return
        ok, msg = is_valid_password(password)
        if not ok:
            st.error(msg)
            return
        if password != confirm_password:
            st.error("Passwords do not match.")
            return

        users[username] = {
            "email": email,
            "password_hash": hash_value(password),
            "security_question": question,
            "security_answer_hash": hash_value(answer.strip().lower()),
        }
        save_users(users)
        st.success("Account created! Please log in.")
        st.session_state.page = "login"
        st.rerun()

    if st.button("Back to Login"):
        st.session_state.page = "login"
        st.rerun()


def forgot_password_page():
    st.title("🔁 Forgot Password")
    route = st.radio("Choose a recovery method", ["Security Question", "Email OTP"])

    if route == "Security Question":
        username = st.text_input("Username")
        if username and username in users:
            st.info(users[username]["security_question"])
        answer = st.text_input("Answer")
        new_password = st.text_input("New Password", type="password", key="sq_new_pw")
        confirm_new = st.text_input("Confirm New Password", type="password", key="sq_confirm_pw")

        if st.button("Reset Password", use_container_width=True):
            if not all([username, answer, new_password, confirm_new]):
                st.error("All fields are required.")
                return
            if username not in users:
                st.error("Username not found.")
                return
            if not verify_value(answer.strip().lower(), users[username]["security_answer_hash"]):
                st.error("Security answer is incorrect.")
                return
            ok, msg = is_valid_password(new_password)
            if not ok:
                st.error(msg)
                return
            if new_password != confirm_new:
                st.error("Passwords do not match.")
                return
            users[username]["password_hash"] = hash_value(new_password)
            save_users(users)
            st.success("Password reset successful! Please log in.")
            st.session_state.page = "login"
            st.rerun()

    else:  # Email OTP route
        email = st.text_input("Registered Email")
        if st.button("Send OTP"):
            if not email:
                st.error("Email is required.")
                return
            matched_username = next((u for u, d in users.items() if d["email"] == email), None)
            if not matched_username:
                st.error("Email not found.")
                return
            otp = generate_otp()
            st.session_state.otp_store[email] = {
                "otp": otp,
                "expires": time.time() + 300,
                "username": matched_username,
            }
            try:
                send_otp_email(email, otp)
                st.success("OTP sent to your email.")
            except Exception as e:
                st.error(f"Failed to send OTP: {e}")

        otp_input = st.text_input("Enter OTP")
        new_password = st.text_input("New Password", type="password", key="otp_new_pw")
        confirm_new = st.text_input("Confirm New Password", type="password", key="otp_confirm_pw")

        if st.button("Verify & Reset", use_container_width=True):
            record = st.session_state.otp_store.get(email)
            if not record:
                st.error("Please request an OTP first.")
                return
            if time.time() > record["expires"]:
                st.error("OTP expired. Please request a new one.")
                return
            if otp_input != record["otp"]:
                st.error("Incorrect OTP.")
                return
            ok, msg = is_valid_password(new_password)
            if not ok:
                st.error(msg)
                return
            if new_password != confirm_new:
                st.error("Passwords do not match.")
                return
            users[record["username"]]["password_hash"] = hash_value(new_password)
            save_users(users)
            del st.session_state.otp_store[email]
            st.success("Password reset successful! Please log in.")
            st.session_state.page = "login"
            st.rerun()

    if st.button("Back to Login", key="back_forgot"):
        st.session_state.page = "login"
        st.rerun()


def dashboard_page():
    payload = verify_jwt(st.session_state.jwt_token) if st.session_state.jwt_token else None
    if not payload:
        st.warning("Session expired. Please log in again.")
        st.session_state.page = "login"
        st.rerun()
        return

    st.title("🏠 Dashboard")
    st.success(f"Welcome, **{payload['sub']}**!")
    st.write(f"Email: {users.get(payload['sub'], {}).get('email', 'N/A')}")

    if st.button("Logout"):
        st.session_state.jwt_token = None
        st.session_state.page = "login"
        st.rerun()


def admin_page():
    st.title("🛠️ Admin Dashboard")
    st.subheader("Registered Users")
    if users:
        for uname, data in users.items():
            st.write(f"**{uname}** — {data['email']}")
    else:
        st.info("No registered users yet.")
    if st.button("Logout", key="admin_logout"):
        st.session_state.page = "login"
        st.rerun()


# --------------------------------------------------------------------------
# Router
# --------------------------------------------------------------------------
page = st.session_state.page
if page == "login":
    login_page()
elif page == "signup":
    signup_page()
elif page == "forgot":
    forgot_password_page()
elif page == "dashboard":
    dashboard_page()
elif page == "admin":
    admin_page()
