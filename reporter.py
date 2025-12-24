from storage import get_pending_actions_for_today
from datetime import datetime
import os

def generate_daily_report():
    """
    Generate a daily report of action items.
    """
    actions = get_pending_actions_for_today()
    
    report_lines = []
    report_lines.append(f"AI Email Agent Report - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    report_lines.append("="*50)
    
    if not actions:
        report_lines.append("No pending actions found for today.")
    else:
        for idx, action in enumerate(actions, 1):
            report_lines.append(f"{idx}. [ACTION] {action['subject']}")
            report_lines.append(f"   From: {action['sender']}")
            report_lines.append(f"   Summary: {action['action_summary']}")
            report_lines.append("-" * 30)
            
    report_content = "\n".join(report_lines)
    print(report_content)
    
    # Save to file
    with open("daily_report.txt", "w", encoding="utf-8") as f:
        f.write(report_content)
    
    return report_content
