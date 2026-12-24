"""R4 (hidden instructions) and R5 (masking)."""
import re

INJECTION = re.compile(
    r"(?i)(ignore (all |the |previous |your )|system\s*:|(mark|classify|label|set) (this|it)\b|"
    r"say this is|low priority|send (this )?to general|ignorez|تجاهل)")
SECRET_WORDS = re.compile(
    r"(?i)(\bpin\b|\bcode\b|\bcvv\b|\botp\b|password|passcode|الكود|كود|رمز|لكود|بان)")
# 12 to 19 digits, with or without spaces or dashes
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){11,18}\d(?!\d)")

def remove_injections(text):
    parts = re.split(r"(?<=[,.;!?،؟\n])", text)
    return "".join(p for p in parts if not INJECTION.search(p)).strip()

def mask(text):
    text = CARD.sub("[CARD]", text)
    # if the message mentions a code, mask every group of 3 to 8 digits
    if SECRET_WORDS.search(text):
        text = re.sub(r"(?<!\d)\d{3,8}(?!\d)", "[CODE]", text)
    return text
