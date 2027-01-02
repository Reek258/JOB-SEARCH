import imaplib
import email
from email import Policy
from bs4 import BeautifulSoup
import os 
from dotenv import load_dotenv

def fetch_alerts():
    load_dotenv()
    user=os.getenv("SMTP_USER")
    password=os.getenv("SMTP_PASS")
    if not user or password:
        raise ValueError("SETUP THE GAMIL CREDENTIALS CORRECTLY OR CHECK THE NAME")
    mail= imaplib.IMAP4_SSL("imap.gmail.com")
    try:
        mail.login(user,password)
        mail.select("job-alerts", readonly=True)
        