# ============================================================
#  pdf_reader.py  —  Extract text from PDF resumes
#
#  Library: pdfplumber (install with: pip install pdfplumber)
#  If PDF reading fails, plain text paste still works fine.
# ============================================================

def read_pdf(file_path):
    """
    Extract all text from a PDF file.
    Returns the text as a single string.
    """
    try:
        import pdfplumber

        full_text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"

        return full_text.strip()

    except ImportError:
        return None   # pdfplumber not installed

    except Exception as e:
        return None   # file unreadable


def read_txt(file_path):
    """
    Read a plain .txt file and return its content.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read().strip()
    except Exception:
        return None


def extract_text_from_file(file_path):
    """
    Auto-detect file type and extract text.
    Supports .pdf and .txt
    """
    if file_path.endswith(".pdf"):
        return read_pdf(file_path)
    elif file_path.endswith(".txt"):
        return read_txt(file_path)
    else:
        return None
