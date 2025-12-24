from imap_tools import MailBox, AND
import os
from dotenv import load_dotenv

load_dotenv()

IMAP_SERVER = os.getenv("IMAP_SERVER")
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

def fetch_emails(limit=10, mark_seen=False):
    """
    Fetch emails from the inbox.
    
    Args:
        limit (int): Max number of emails to fetch.
        mark_seen (bool): Whether to mark fetched emails as seen/read.
        
    Returns:
        list: List of email objects with id, subject, sender, date, text/html.
    """
    if not all([IMAP_SERVER, EMAIL_ADDRESS, EMAIL_PASSWORD]):
        raise ValueError("Missing email credentials in .env")

    print(f"Connecting to {IMAP_SERVER} as {EMAIL_ADDRESS}...")
    
    emails_data = []
    
    try:
        with MailBox(IMAP_SERVER).login(EMAIL_ADDRESS, EMAIL_PASSWORD) as mailbox:
            # fetch emails that are not seen, or all if you prefer. 
            # For this agent, we might want to process ONLY unseen, or last N hours.
            # Let's simple fetch the last N emails from INBOX
            
            # criteria = AND(seen=False) # Uncomment to only fetch unseen
            criteria = "ALL"
            
            for msg in mailbox.fetch(criteria, limit=limit, reverse=True, mark_seen=mark_seen):
                emails_data.append({
                    "id": msg.uid, # IMAP UID is better than Message-ID for folder-scope, but Message-ID is global
                    "message_id": msg.headers.get('message-id', [str(msg.uid)])[0],
                    "subject": msg.subject,
                    "sender": msg.from_,
                    "date": msg.date,
                    "body": msg.text or msg.html,
                })
    except Exception as e:
        print(f"Error fetching emails: {e}")
        
    return emails_data
