import imaplib, smtplib, email, os, datetime
from email.message import EmailMessage
if datetime.date.today() > datetime.date(2026, 12, 16):
    print("stop date passed"); raise SystemExit(0)
addr = os.environ["MAIL_ADDRESS"]; pw = os.environ["SMTP_PASS"]; host = os.environ.get("SMTP_HOST", "mail.nichtagentur.at")
m = imaplib.IMAP4_SSL(host, 993); m.login(addr, pw); m.select("INBOX")
_, d = m.search(None, "UNSEEN")
n = 0
for num in d[0].split()[:5]:
    _, data = m.fetch(num, "(BODY.PEEK[HEADER])")
    msg = email.message_from_bytes(data[0][1])
    sender = email.utils.parseaddr(msg.get("From", ""))[1]
    auto = msg.get("Auto-Submitted", "no") != "no" or "mailer-daemon" in sender.lower() or "noreply" in sender.lower() or sender.lower() == addr.lower()
    m.store(num, "+FLAGS", "\\Seen")
    if auto or not sender: continue
    r = EmailMessage(); r["From"] = addr; r["To"] = sender; r["Subject"] = "Re: " + msg.get("Subject", ""); r["Auto-Submitted"] = "auto-replied"
    r.set_content("Test-Antwort vom Mail-Agenten")
    s = smtplib.SMTP(host, 587); s.starttls(); s.login(addr, pw); s.send_message(r); s.quit(); n += 1
print("answered", n)
