import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()


def send_digest_email(email_body: str, digest_date: str, item_count: int):
    """
    Send the daily FinTech digest via Gmail SMTP.
    Requires GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env
    """
    sender_email = os.getenv("GMAIL_ADDRESS")
    app_password = os.getenv("GMAIL_APP_PASSWORD")
    recipient_email = os.getenv("RECIPIENT_EMAIL", "urveshgawde8@gmail.com")

    if not sender_email or not app_password:
        print("[EMAIL] ERROR: GMAIL_ADDRESS or GMAIL_APP_PASSWORD not set in .env")
        print("[EMAIL] Skipping email send. Digest printed to console only.")
        return False

    # Build the email
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"FinTech Intelligence Digest - {digest_date} ({item_count} stories)"
    msg["From"] = f"FinTech Agent <{sender_email}>"
    msg["To"] = recipient_email

    # Plain text version (strip markdown symbols)
    plain_text = email_body.replace("**", "").replace("*", "").replace("`", "")

    # HTML version for better formatting
    html_body = _build_html_email(email_body, digest_date, item_count)

    msg.attach(MIMEText(plain_text, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, app_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
        print(f"[EMAIL] Digest sent successfully to {recipient_email}")
        return True
    except smtplib.SMTPAuthenticationError:
        print("[EMAIL] Authentication failed. Check GMAIL_APP_PASSWORD.")
        print("[EMAIL] Generate one at: https://myaccount.google.com/apppasswords")
        return False
    except Exception as e:
        print(f"[EMAIL] Failed to send: {e}")
        return False


def _convert_markdown(text: str) -> str:
    """Convert markdown formatting to HTML tags."""
    import re
    # **bold** -> <strong>bold</strong>
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    # *italic* -> <em>italic</em>
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    # `code` -> <code>code</code>
    text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
    return text


def _build_html_email(email_body: str, digest_date: str, item_count: int) -> str:
    """
    Convert plain text digest into a clean, professional HTML email.
    """
    # Convert plain text lines into HTML paragraphs
    lines = email_body.strip().split("\n")
    html_lines = []

    for line in lines:
        stripped = line.strip()
        if not stripped:
            html_lines.append("<br/>")
        elif stripped.startswith("http"):
            html_lines.append(
                f'<a href="{stripped}" style="color:#2563eb;text-decoration:none;">'
                f'{stripped}</a><br/>'
            )
        elif stripped.startswith("Top of Mind"):
            clean = _convert_markdown(stripped)
            html_lines.append(
                f'<h2 style="color:#1e293b;border-bottom:2px solid #3b82f6;'
                f'padding-bottom:8px;margin-top:16px;">{clean}</h2>'
            )
        elif stripped.endswith(":") and len(stripped) < 60:
            # Category headers
            clean = _convert_markdown(stripped)
            html_lines.append(
                f'<h3 style="color:#334155;margin-top:20px;margin-bottom:4px;">'
                f'{clean}</h3>'
            )
        else:
            clean = _convert_markdown(stripped)
            html_lines.append(f"<p style='margin:4px 0;color:#334155;'>{clean}</p>")

    body_content = "\n".join(html_lines)

    return f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"></head>
    <body style="font-family:'Segoe UI',Arial,sans-serif;max-width:640px;
                 margin:0 auto;padding:24px;background:#f8fafc;">
      <div style="background:linear-gradient(135deg,#1e3a5f,#2563eb);
                  padding:24px;border-radius:12px 12px 0 0;text-align:center;">
        <h1 style="color:#ffffff;margin:0;font-size:22px;">
          FinTech Intelligence Digest
        </h1>
        <p style="color:#93c5fd;margin:8px 0 0 0;font-size:14px;">
          {digest_date} &bull; {item_count} stories &bull; Last 24 hours
        </p>
      </div>
      <div style="background:#ffffff;padding:24px;border:1px solid #e2e8f0;
                  border-radius:0 0 12px 12px;">
        {body_content}
      </div>
      <p style="text-align:center;color:#94a3b8;font-size:11px;margin-top:16px;">
        Powered by FinTech Intelligence Agent &bull; Automated daily digest
      </p>
    </body>
    </html>
    """
