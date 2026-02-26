import logging
import smtplib
import socket
from email.mime.text import MIMEText

from app.config.settings import get_settings


logger = logging.getLogger(__name__)
settings = get_settings()


class EmailService:
    def send_email(self, to_email: str, subject: str, body: str) -> bool:
        smtp_username = (settings.smtp_username or "").strip()
        smtp_password = (settings.smtp_password or "").replace(" ", "").strip()

        print("SMTP USER:", smtp_username)
        print("SMTP PASS:", smtp_password)
        print("PASS LENGTH:", len(smtp_password))

        if (
            not smtp_username
            or not smtp_password
            or smtp_username.startswith("your_")
            or smtp_password.startswith("your_")
        ):
            logger.error("SMTP is not configured. Set SMTP_USERNAME and SMTP_PASSWORD in backend/.env")
            return False

        # Gmail usually requires authenticated sender == account address.
        from_email = smtp_username if settings.smtp_host.endswith("gmail.com") else settings.sender_email

        msg = MIMEText(body, "plain", "utf-8")
        msg["Subject"] = subject
        msg["From"] = from_email
        msg["To"] = to_email

        last_error: Exception | None = None

        try:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as server:
                server.ehlo()
                if settings.smtp_use_tls:
                    server.starttls()
                    server.ehlo()
                server.login(smtp_username, smtp_password)
                server.sendmail(from_email, [to_email], msg.as_string())
            return True
        except Exception as exc:
            last_error = exc

        # Fallback for Gmail/network edge cases: SMTPS over 465.
        try:
            is_gmail = settings.smtp_host.endswith("gmail.com")
            if settings.smtp_use_ssl_fallback and is_gmail:
                with smtplib.SMTP_SSL(settings.smtp_host, 465, timeout=20) as server:
                    server.login(smtp_username, smtp_password)
                    server.sendmail(from_email, [to_email], msg.as_string())
                return True
        except Exception as exc:
            last_error = exc

        if isinstance(last_error, smtplib.SMTPAuthenticationError):
            smtp_msg = ""
            try:
                smtp_msg = (last_error.smtp_error or b"").decode("utf-8", errors="ignore")
            except Exception:
                smtp_msg = str(last_error)
            logger.error(
                "Email delivery failed: SMTP authentication error. "
                "Check Gmail app password and account security. Gmail says: %s",
                smtp_msg,
            )
        elif isinstance(last_error, (smtplib.SMTPConnectError, socket.timeout, TimeoutError)):
            logger.error("Email delivery failed: SMTP connection timeout or refusal. Check host/port/firewall.")
        else:
            logger.exception("Email delivery failed for %s: %s", to_email, last_error)

        return False
