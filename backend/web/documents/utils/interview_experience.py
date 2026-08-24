import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader


MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_TEXT_LENGTH = 50000
SUPPORTED_EXTENSIONS = {'.txt', '.md', '.pdf', '.docx'}


class InterviewExperienceError(ValueError):
    pass


def _decode_text(raw):
    for encoding in ('utf-8-sig', 'gb18030'):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise InterviewExperienceError('无法识别文件编码，请使用 UTF-8 编码的文本文件')


def _normalize_text(text):
    text = text.replace('\x00', '')
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()[:MAX_TEXT_LENGTH]


def extract_interview_experience(uploaded_file):
    extension = Path(uploaded_file.name).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise InterviewExperienceError('面经仅支持 TXT、Markdown、PDF 或 DOCX 文件')
    if uploaded_file.size > MAX_FILE_SIZE:
        raise InterviewExperienceError('面经文件不能超过 10 MB')

    try:
        if extension in {'.txt', '.md'}:
            text = _decode_text(uploaded_file.read())
        elif extension == '.pdf':
            reader = PdfReader(uploaded_file)
            text = '\n\n'.join(page.extract_text() or '' for page in reader.pages)
        else:
            document = Document(uploaded_file)
            text = '\n'.join(paragraph.text for paragraph in document.paragraphs)
    except InterviewExperienceError:
        raise
    except Exception as exc:
        raise InterviewExperienceError('面经文件解析失败，请检查文件是否完整') from exc
    finally:
        uploaded_file.seek(0)

    text = _normalize_text(text)
    if not text:
        raise InterviewExperienceError('面经文件中没有可读取的文字')
    return text
