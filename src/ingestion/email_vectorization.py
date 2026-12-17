
import os
import numpy as np
# Fix: Replace wildcard import with explicit imports and remove unused DATA_DIR import
from src.ingestion.parse_text_funcs import (
    split_headers_and_body,
    get_number_of_chars,
    get_number_of_nonempty_lines,
    get_number_of_total_lines,
    get_local_time_sent,
    determine_day_bucket,
    get_weekday_sent,
    is_reply,
    subject_capitalization_ratio,
    subject_punctuation_density,
    number_of_links,
    capitalization_frequency,
    perc_lines_beginning_greater_than,
    avg_word_length,
    unique_word_ratio,
    punctuation_count,
    has_html,
    html_tags_count,
    visible_to_markup_ratio,
    return_path_and_from_align,
)
from src.config import NUMERICAL_DATA, SPAM_EMAILS_PATH, HAM_EMAILS_PATH

features = 19  # Update this counter with the current number of features


def vectorize_email(email_text):
    """"""
    # Fix: Tokenize body words only so SMTP headers do not pollute avg_word_length and unique_word_ratio
    _, body = split_headers_and_body(email_text)
    words_list = body.split()
    vector = np.zeros(features, dtype=np.float64)

    # Length-related coordinates
    vector[0] = get_number_of_chars(email_text)
    non_empty_lines = get_number_of_nonempty_lines(email_text)
    vector[1] = non_empty_lines
    total_lines = get_number_of_total_lines(email_text)
    vector[2] = total_lines

    # Time-related coordinates
    time_sent = get_local_time_sent(email_text)
    vector[3] = determine_day_bucket(time_sent)
    week_day = get_weekday_sent(email_text)
    days_match = {'Mon': 0, 'Tue': 1, 'Wed': 2, 'Thu': 3, 'Fri': 4, 'Sat': 5, 'Sun': 6}
    # Fix: Return None (NaN) instead of -1 for invalid weekdays so downstream imputation handles them cleanly without crashing
    day_num = days_match.get(week_day.capitalize(), None) if week_day else None
    vector[4] = day_num

    # Subject-related coordinates
    reply = is_reply(email_text)
    vector[5] = int(reply)
    vector[6] = subject_capitalization_ratio(email_text)
    vector[7] = subject_punctuation_density(email_text)

    # Content-related coordinates
    vector[8] = number_of_links(email_text)
    empty_total_ratio = (total_lines - non_empty_lines) / total_lines if total_lines else 0.0
    vector[9] = empty_total_ratio
    vector[10] = capitalization_frequency(email_text)
    vector[11] = perc_lines_beginning_greater_than(email_text)
    vector[12] = avg_word_length(words_list)
    vector[13] = unique_word_ratio(words_list)
    vector[14] = punctuation_count(email_text)

    # Structure-related coordinates
    vector[15] = int(has_html(email_text))
    vector[16] = html_tags_count(email_text)
    vector[17] = visible_to_markup_ratio(email_text)

    # Header-related coordinates
    vector[18] = int(return_path_and_from_align(email_text))

    return vector


def X_compute():
    os.makedirs(NUMERICAL_DATA, exist_ok=True)

    # Fix: Collect file lists via os.scandir with is_file() to guarantee row count matches iterated files
    spam_files = [entry.path for entry in os.scandir(SPAM_EMAILS_PATH) if entry.is_file()]
    ham_files = [entry.path for entry in os.scandir(HAM_EMAILS_PATH) if entry.is_file()]
    total_emails = len(spam_files) + len(ham_files)

    # Pre-allocate memory to save some time
    X = np.zeros((total_emails, features), dtype=np.float64)
    # Fix: Store labels explicitly as int64 instead of uninitialized float64
    y = np.empty((total_emails,), dtype=np.int64)

    row_idx = 0

    for filepath in spam_files:
        # Fix: Specify encoding='utf-8' explicitly with errors='replace' for cross-platform safety
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            text = f.read()
        X[row_idx] = vectorize_email(text)
        y[row_idx] = 1
        row_idx += 1

    for filepath in ham_files:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            text = f.read()
        X[row_idx] = vectorize_email(text)
        y[row_idx] = 0
        row_idx += 1

    np.save(NUMERICAL_DATA / "X.npy", X)
    np.save(NUMERICAL_DATA / "y.npy", y)


if __name__ == "__main__":
    X_compute()