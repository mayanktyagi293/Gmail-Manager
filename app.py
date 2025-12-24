import streamlit as st
import pandas as pd
from storage import get_pending_actions_for_today, get_recent_emails, init_db
from main import process_new_emails
import time

# Page Config
st.set_page_config(
    page_title="AI Email Agent",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for aesthetics
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
    }
    .main-header {
        font-size: 2.5rem;
        color: #1E1E1E;
        text-align: center;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Helper to load data
def load_data():
    actions = get_pending_actions_for_today()
    recent = get_recent_emails(limit=50)
    return actions, recent

def main():
    st.markdown("<h1 class='main-header'>📧 AI Email Agent Dashboard</h1>", unsafe_allow_html=True)

    # Sidebar
    st.sidebar.title("Controls")
    
    if st.sidebar.button("🔄 Check for New Emails"):
        with st.spinner("Fetching and Analyzing emails..."):
            try:
                count = process_new_emails(limit=10)
                if count > 0:
                    st.success(f"Processed {count} new emails!")
                else:
                    st.info("No new emails found.")
                time.sleep(1) # Pause for effect
            except Exception as e:
                st.error(f"Error processing emails: {e}")
                
    st.sidebar.markdown("---")
    st.sidebar.info("This agent uses **Google Gemini** to analyze your inbox and identify actionable items.")

    # Data Loading
    init_db() # Ensure DB is ready
    actions, recent = load_data()

    # Tabs
    tab1, tab2 = st.tabs(["🚀 Action Items", "📜 History Log"])

    with tab1:
        st.subheader("Today's Pending Actions")
        
        if not actions:
            st.success("🎉 No pending actions for today! You're all caught up.")
        else:
            for item in actions:
                with st.expander(f"🔴 {item['subject']}", expanded=True):
                    st.markdown(f"**From:** {item['sender']}")
                    st.markdown(f"**Date Processed:** {item['processed_date']}")
                    st.markdown(f"**Action Required:**\n> {item['action_summary']}")

    with tab2:
        st.subheader("Recent Activity Log")
        
        if not recent:
            st.write("No activity logs found.")
        else:
            # Convert to DataFrame for nicer table
            data = []
            for r in recent:
                data.append({
                    "Subject": r['subject'],
                    "Sender": r['sender'],
                    "Action Required": "✅ Yes" if r['action_required'] else "❌ No",
                    "Summary": r['action_summary'],
                    "Processed At": r['processed_date']
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)

if __name__ == "__main__":
    main()
