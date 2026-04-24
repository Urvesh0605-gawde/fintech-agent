import json
from datetime import datetime
from fintech_agent.workflow import create_workflow
from fintech_agent.scripts.email_sender import send_digest_email


def run_agent():
    print("=" * 60)
    print("  FinTech Intelligence Agent")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Initialize state
    initial_state = {
        "digest_date": datetime.now().strftime("%Y-%m-%d"),
        "time_window_hours": 24,
        "raw_articles": [],
        "classified_articles": [],
        "included_items": [],
        "retry_count": 0,
        "error": None,
        "final_json": None,
        "email_body": None
    }

    # Create and run workflow
    app = create_workflow()

    print(f"\nRunning digest for {initial_state['digest_date']}...")
    result = app.invoke(initial_state)

    # Output results to console
    if result.get("final_json"):
        print("\n=== FINAL DIGEST (JSON) ===")
        print(json.dumps(result["final_json"], indent=2))

    if result.get("email_body"):
        print("\n=== EMAIL BODY ===")
        print(result["email_body"])

    # Send email
    if result.get("email_body"):
        item_count = len(result.get("included_items", []))
        send_digest_email(
            email_body=result["email_body"],
            digest_date=initial_state["digest_date"],
            item_count=item_count
        )
    else:
        print("\n[WARN] No email body generated. Skipping email.")

    print("\n--- Agent Run Complete ---")
    return result


if __name__ == "__main__":
    run_agent()
