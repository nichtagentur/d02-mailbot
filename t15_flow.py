import os, sys, time, imaplib, smtplib, email, json, urllib.request
from email.message import EmailMessage
E = os.environ; H = "mail.nichtagentur.at"
OWN, OWNP = E["MAIL_ADDRESS"], E["SMTP_PASS"]
USR, USRP = E["MAIL_USER_ADDRESS"], E["MAIL_USER_PASS"]
CHAT = "https://d02-chatbot.nichtagentur.workers.dev/api/chat"
def send(frm, pw, to, subj, body, extra=None):
    m = EmailMessage(); m["From"], m["To"], m["Subject"] = frm, to, subj
    if extra: [m.__setitem__(k, v) for k, v in extra.items()]
    m.set_content(body)
    with smtplib.SMTP(H, 587, timeout=30) as s:
        s.starttls(); s.login(frm, pw); s.send_message(m)
def find(addr, pw, subj, maxs):
    t0 = time.time()
    while time.time() - t0 < maxs:
        c = imaplib.IMAP4_SSL(H, 993); c.login(addr, pw)
        for f in ("INBOX", "Junk"):
            if c.select(f)[0] != "OK": continue
            typ, d = c.search(None, "SUBJECT", f'"{subj}"')
            if d[0].split():
                n = d[0].split()[-1]; raw = c.fetch(n, "(RFC822)")[1][0][1]
                c.logout(); return f, email.message_from_bytes(raw), int(time.time() - t0)
        c.logout(); time.sleep(5)
    return None, None, None
def body(m):
    p = m.get_payload(decode=True) if not m.is_multipart() else m.get_payload()[0].get_payload(decode=True)
    return p.decode("utf-8", "replace")
def trash(addr, pw, folder, subj):
    c = imaplib.IMAP4_SSL(H, 993); c.login(addr, pw); c.select(folder)
    d = c.search(None, "SUBJECT", f'"{subj}"')[1][0].split()
    for n in d: c.copy(n, "Trash"); c.store(n, "+FLAGS", "\\Deleted")
    c.expunge(); c.logout(); return len(d)
subj = f"T15 Abfahrt {int(time.time())}"
send(USR, USRP, OWN, subj, "Wann fährt die U3 ab Neubaugasse?")
print("sent", subj)
f, m, s = find(OWN, OWNP, subj, 120)
print("own received:", f, s)
if not m: sys.exit(1)
q = body(m)
req = urllib.request.Request(CHAT, json.dumps({"question": q}).encode(), {"Content-Type": "application/json", "User-Agent": "d02-mailbot/1.0"})
ans = json.load(urllib.request.urlopen(req, timeout=60))
send(OWN, OWNP, USR, "Re: " + subj, f"{ans['answer']}\n\n(Kosten: ${ans['costUsd']})", {"Auto-Submitted": "auto-replied", "In-Reply-To": m["Message-ID"] or ""})
print("answered")
f2, m2, s2 = find(USR, USRP, "Re: " + subj, 120)
print("user received:", f2, s2)
if m2: print(body(m2))
for a, p, fo, sj in [(OWN, OWNP, f, subj), (USR, USRP, f2, "Re: " + subj)]:
    if fo: print("trashed", trash(a, p, fo, sj))
print("old trashed", trash(OWN, OWNP, "INBOX", "T15 Abfahrt 1797330650"))
