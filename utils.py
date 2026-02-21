import smtplib
from email.message import EmailMessage
from pypdf import PdfReader
import io

def extract_text_from_pdf(pdf_file_bytes):
    """Parses text from a PDF file object/bytes."""
    try:
        reader = PdfReader(io.BytesIO(pdf_file_bytes))
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text.strip()
    except Exception as e:
        return f"Error extracting text: {e}"

def send_email(to_email, subject, body, attachment_bytes=None, attachment_name="Resume.pdf", user_email=None, app_password=None):
    """Sends an email with an optional PDF attachment via SMTP."""
    if not user_email or not app_password:
        return False, "Missing user_email or app_password"
    
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = user_email
    msg['To'] = to_email
    msg.set_content(body)
    
    if attachment_bytes:
        msg.add_attachment(attachment_bytes, maintype='application', subtype='pdf', filename=attachment_name)
    
    try:
        # Assuming Gmail for standard SMTP configuration
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(user_email, app_password)
        server.send_message(msg)
        server.quit()
        return True, "Email sent successfully"
    except smtplib.SMTPAuthenticationError:
        return False, "SMTP Authentication Error: Check your App Password."
    except Exception as e:
        return False, f"SMTP Error: {str(e)}"
