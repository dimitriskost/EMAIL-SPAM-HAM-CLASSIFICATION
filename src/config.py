
from pathlib import Path


# Dirs
ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT/"data"
DOCS_DIR = ROOT/"docs"
ZIPFILES_PATH = DATA_DIR / "zipfiles"
RAW_FILES_PATH = DATA_DIR / "emails"
SPAM_EMAILS_PATH = DATA_DIR / "all_spam"
HAM_EMAILS_PATH = DATA_DIR / "all_ham"
NUMERICAL_DATA = DATA_DIR / "numerical"
MODELS = DATA_DIR / "models"


# Download links
LINKS = [
    ("https://spamassassin.apache.org/old/publiccorpus/20021010_easy_ham.tar.bz2", "20021010_easy_ham.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20021010_hard_ham.tar.bz2", "20021010_hard_ham.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20021010_spam.tar.bz2", "20021010_spam.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20030228_easy_ham.tar.bz2", "20030228_easy_ham.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20030228_easy_ham_2.tar.bz2", "20030228_easy_ham_2.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20030228_hard_ham.tar.bz2", "20030228_hard_ham.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20030228_spam.tar.bz2", "20030228_spam.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20030228_spam_2.tar.bz2", "20030228_spam_2.tar.bz2"),
    ("https://spamassassin.apache.org/old/publiccorpus/20050311_spam_2.tar.bz2", "20050311_spam_2.tar.bz2")
]

