import argparse
from storage import init_db, email_exists, save_email_result
from email_service import fetch_emails
from ai_service import analyze_email
from reporter import generate_daily_report
import time

def process_new_emails(limit=10):
    """
    Fetch and analyze new emails.
    Returns:
        int: Number of new emails processed.
    """
    print("Initializing Agent...")
    init_db()
    
    print("Fetching emails...")
    try:
        emails = fetch_emails(limit=limit)
    except Exception as e:
        print(f"Failed to fetch emails: {e}")
        return 0

    print(f"Found {len(emails)} emails. Processing...")
    
    new_processed_count = 0
    
    for email in emails:
        if email_exists(email["message_id"]):
            print(f"Skipping already processed email: {email['subject'][:30]}...")
            continue
            
        safe_subject = email['subject'][:30].encode('ascii', 'ignore').decode('ascii')
        print(f"Analyzing: {safe_subject}...")
        analysis = analyze_email(email['subject'], email['body'], email['sender'])
        
        save_email_result(
            email["message_id"],
            email["subject"],
            email["sender"],
            analysis["action_required"],
            analysis["summary"]
        )
        new_processed_count += 1
        # Sleep briefly to avoid rate limits if necessary
        # time.sleep(1)

    print(f"Processing complete. {new_processed_count} new emails analyzed.")
    return new_processed_count

def main():
    parser = argparse.ArgumentParser(description="AI Email Agent")
    parser.add_argument("--limit", type=int, default=10, help="Number of emails to fetch")
    args = parser.parse_args()

    new_count = process_new_emails(limit=args.limit)
    
    if new_count > 0:
        print("\nGenerating Report:")
        generate_daily_report()
    else:
        print("No new emails to report.")

if __name__ == "__main__":
    main()
