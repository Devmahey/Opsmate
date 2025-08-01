import streamlit as st
import yaml
from yaml.loader import SafeLoader
import utils
import os

# Session State Initialization
for key in ["authentication_status", "username", "name", "role"]:
    if key not in st.session_state:
        st.session_state[key] = None if key == "authentication_status" else ""

# Load/save config
def load_config():
    with open("config.yaml") as file:
        return yaml.load(file, Loader=SafeLoader)

def save_config(config):
    with open("config.yaml", "w") as file:
        yaml.dump(config, file, default_flow_style=False)

config = load_config()

def safe_switch_page(path):
    try:
        st.switch_page(path)
    except Exception as e:
        st.warning("Switch Pages to access the Chat app")

def login():
    st.subheader("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        users = config["credentials"]["usernames"]
        if username in users and utils.check_password(password, users[username]["password"]):
            st.session_state["authentication_status"] = True
            st.session_state["username"] = username
            st.session_state["name"] = users[username]["name"]
            st.session_state["role"] = users[username].get("role", "viewer")  # default to viewer
            st.success("Login successful.")
            safe_switch_page(r'/pages/chat_app.py')
        else:
            st.error("Invalid username or password.")

def signup():
    st.subheader("Sign Up")
    new_username = st.text_input("New Username")
    new_email = st.text_input("Email")
    new_name = st.text_input("Full Name")
    new_password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")
    # role = st.selectbox("Role", ["viewer", "admin"])

    if st.button("Register"):
        if new_username in config["credentials"]["usernames"]:
            st.error("Username already exists.")
        elif new_password != confirm_password:
            st.error("Passwords do not match.")
        else:
            hashed_pw = utils.hash_password(new_password)
            config["credentials"]["usernames"][new_username] = {
                "email": new_email,
                "name": new_name,
                "password": hashed_pw,
                # "role": role,
            }
            save_config(config)
            st.success("User registered. Please login.")
            st.rerun()

def logout():
    for key in ["authentication_status", "username", "name", "role"]:
        st.session_state[key] = None if key == "authentication_status" else ""
    st.success("Logged out.")
    st.rerun()

# UI
st.sidebar.image('Company_Logo', use_container_width=True)

st.sidebar.title("Navigation")
choice = st.sidebar.radio("Go to", ["Login", "Sign Up"])

if st.session_state["authentication_status"]:
    st.sidebar.write(f"Logged in as: *{st.session_state['name']}* ({st.session_state['role']})")
    if st.sidebar.button("Logout"):
        logout()
    safe_switch_page(r'/pages/chat_app.py')
else:
    if choice == "Login":
        login()
    else:
        signup()
