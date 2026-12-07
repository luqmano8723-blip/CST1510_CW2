import streamlit as st

def init_session():
    """Make sure the login values exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""

def log_in(username, role):
    """Remember that this person is logged in."""
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role

def log_out():
    """Forget the logged-in person."""
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""

def require_login():
    """Put this at the top of a protected page. It stops the page if nobody is logged in."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop() 
    st.sidebar.write("Logged in as **" + st.session_state["username"] + "**")

