#!/usr/bin/env python3
"""Clean website_info.txt into a compact factual digest for the chatbot."""

from __future__ import annotations

import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE / "website_info.txt"
BACKUP = BASE / "website_info.original.txt"
MAX_WORDS = 3000

NOISE = re.compile(
    r"^(home|about us?|admission|admissions|courses?|contact|contact us|gallery|faculty|"
    r"placements?|reviews?|faq|faqs|blog|results?|branches?|our story|our mission|"
    r"student success|what our students say|explore more|call now|enroll now|apply now|"
    r"book free demo|get started|read more|view more|details|whatsapp.*|call us.*|"
    r"send message|submit|subscribe|follow us|privacy policy|terms.*|refund policy|"
    r"sitemap|all rights reserved|cookie.*|we use cookies.*|accept.*|close|menu|search|"
    r"student stories|success stories|our branches.*|campus life|life at.*)$",
    re.I,
)

SOCIAL = re.compile(r"\b(facebook|instagram|twitter|linkedin|youtube|telegram channel|social media links?)\b", re.I)
COOKIE = re.compile(r"\bcookie", re.I)
FOOTER = re.compile(r"©|all rights reserved|privacy policy|refund policy|sitemap", re.I)

ADDR_HINT = re.compile(r"(road|\brd\b|colony|chowk|bus stand|opp\.|nagar|agency|sector|street|address)", re.I)
ADDR_BAD = re.compile(r"(\bkm\b|journey|buses|route|drive|highway|travel|distance|cab|auto|hours?)", re.I)

PHONE_TOKEN = re.compile(r"(?<![\d])(?:\+?91[\s-]?)?(?:\d{5}[\s-]\d{5}|\d{10}|01746-\d{6})(?![\d])")

TIME_LINE = re.compile(
    r"\b\d{1,2}(?::\d{2})?\s*[ap]m\b|\b\d{1,2}\s*[ap]m\b|"
    r"batch timings?|batch slots?|morning, evening|evening & weekend|weekend batches",
    re.I,
)

DUR_LINE = re.compile(
    r"(\d+(?:\.\d+)?)\s*(?:[-–]\s*(\d+(?:\.\d+)?)\s*)?(months?|years?|hours?|hrs?|weeks?)\b",
    re.I,
)
DUR_PAREN = re.compile(r"^(.+?)\s*\((\d+(?:\.\d+)?)([MY])\)$")
FEE_TOKEN = re.compile(r"₹\s?[\d,]+")

COURSE_SPECS = [
    ("DVP-BCC — Digital Village Project for BCC", r"DVP-BCC|Digital Village Project for BCC"),
    ("DVP-CCC — Digital Village Project for CCC", r"DVP-CCC|Digital Village Project for CCC"),
    ("CCC+ — Enhanced Computer Course", r"CCC\+|CCC Plus"),
    ("BCC — Basic Computer Course", r"^BCC\b|Basic Computer"),
    ("CCC — Course on Computer Concepts", r"^CCC\b|Course on Computer Concepts"),
    ("O Level Computer Course", r"\bO Level\b"),
    ("A Level Computer Course", r"\bA Level\b"),
    ("AI Digital Pro", r"AI Digital Pro"),
    ("Python Programming", r"\bPython\b"),
    ("Java Programming", r"\bJava\b"),
    ("C Programming", r"\bC Programming\b"),
    ("Tally Prime with GST", r"\bTally\b"),
    ("Digital Marketing", r"Digital Marketing"),
    ("Cyber Security", r"Cyber Security"),
    ("Hardware & Networking", r"Hardware & Networking"),
    ("Office Automation & Accounting", r"Office Automation"),
    ("Web Technology", r"Web Technology"),
    ("Data Analysis Associate", r"Data Analysis"),
    ("Software Development", r"Software Development"),
    ("Digital Accounting", r"Digital Accounting"),
    ("Artificial Intelligence", r"Artificial Intelligence"),
    ("IoT — Internet of Things", r"IoT|Internet of Things"),
    ("Graphic Designing", r"Graphic Design"),
    ("Web Designing & Multimedia", r"Web Designing"),
    ("CCA — Certificate in Computer Applications", r"\bCCA\b"),
    ("ADCA — Advanced Diploma in Computer Applications", r"\bADCA\b"),
    ("DCA — Diploma in Computer Applications", r"\bDCA\b"),
    ("Fire & Safety — Diploma/Certificate in Fire and Industrial Safety", r"Fire (?:&|and) Safety|Fire and Industrial Safety"),
    ("Data Entry", r"Data Entry"),
]

FEE_LINES = {
    "₹35,000": "AI Digital Pro",
    "₹20,000": "O Level Computer Course",
    "₹36,000": "A Level Computer Course",
    "₹4,500": "BCC — Basic Computer Course",
    "₹6,500": "BCC — Basic Computer Course",
    "₹6,000": "CCC — Course on Computer Concepts",
}

NOTES = {
    "DVP-BCC — Digital Village Project for BCC": "basic computing, digital services, online applications",
    "DVP-CCC — Digital Village Project for CCC": "CCC syllabus tailored for the Digital Village Project",
    "CCC+ — Enhanced Computer Course": "enhanced CCC",
    "BCC — Basic Computer Course": "first step for Govt Group C jobs; beginner friendly",
    "CCC — Course on Computer Concepts": "NIELIT/govt certified; mandatory for Haryana govt posts (Clerk, Patwari, Gram Sachiv); 80 hours; 10th pass; fast-track available; offline with online option",
    "O Level Computer Course": "govt IT posts (Group B & C)",
    "A Level Computer Course": "advanced govt IT diploma",
    "AI Digital Pro": "10th pass or above; government certificate; monthly installments; offline",
    "Python Programming": "software and technology roles",
    "Java Programming": "software development",
    "C Programming": "programming fundamentals",
    "Tally Prime with GST": "accounting and finance careers",
    "Digital Marketing": "online marketing and freelancing",
    "Cyber Security": "cyber security fundamentals",
    "Hardware & Networking": "hardware and networking",
    "Office Automation & Accounting": "office automation and accounting",
    "Web Technology": "web technology",
    "Data Analysis Associate": "data analysis",
    "Software Development": "software development",
    "Digital Accounting": "digital accounting",
    "Artificial Intelligence": "artificial intelligence",
    "IoT — Internet of Things": "internet of things",
    "Graphic Designing": "graphic design",
    "Web Designing & Multimedia": "web design and multimedia",
    "CCA — Certificate in Computer Applications": "computer applications certificate",
    "ADCA — Advanced Diploma in Computer Applications": "advanced computer applications diploma",
    "DCA — Diploma in Computer Applications": "computer applications diploma",
    "Fire & Safety — Diploma/Certificate in Fire and Industrial Safety": "government-approved fire and industrial safety diploma/certificate",
    "Data Entry": "data entry operator training",
}


def demojibake(text: str) -> str:
    try:
        return text.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def load_lines() -> list[str]:
    if BACKUP.exists():
        raw = BACKUP.read_text(encoding="utf-8")
    else:
        raw = SRC.read_text(encoding="utf-8")
        BACKUP.write_text(raw, encoding="utf-8")

    lines: list[str] = []
    seen: set[str] = set()
    for raw_line in raw.splitlines():
        line = re.sub(r"\s+", " ", demojibake(raw_line.replace("\xa0", " "))).strip()
        if not line:
            continue
        if re.fullmatch(r"-{3,}\s*https?://\S+\s*-{3,}", line):
            continue
        if re.fullmatch(r"https?://\S+\s*-{3,}", line):
            continue
        if NOISE.match(line) or SOCIAL.search(line) or COOKIE.search(line) or FOOTER.search(line):
            continue
        key = re.sub(r"[^0-9a-z₹+%.]", "", line.lower())
        if not key or key in seen:
            continue
        seen.add(key)
        lines.append(line)
    return lines


def one(pattern: str, lines: list[str]) -> str:
    for line in lines:
        if re.search(pattern, line, re.I):
            return line
    return ""


def norm_key(text: str) -> str:
    return re.sub(r"[^0-9a-z₹+%.]", "", text.lower())


def canon_duration(num: str, unit: str) -> str:
    unit = unit.lower()
    value = float(num)
    if value == int(value):
        value = int(value)
    if value == 1 and unit.endswith("s"):
        unit = unit[:-1]
    return f"{value:g} {unit}"


def merge_durations(values: list[str]) -> list[str]:
    groups: dict[str, list[float]] = {}
    for value in values:
        match = re.match(r"(\d+(?:\.\d+)?)(?:[–-](\d+(?:\.\d+)?))?\s*(months?|years?)\b", value)
        if not match:
            continue
        unit = "month" if match.group(3).lower().startswith("month") else "year"
        low = float(match.group(1))
        high = float(match.group(2)) if match.group(2) else low
        groups.setdefault(unit, []).extend([low, high])
    merged = []
    for unit in ("month", "year"):
        if unit not in groups:
            continue
        low, high = min(groups[unit]), max(groups[unit])
        if low == high:
            merged.append(canon_duration(f"{low:g}", unit + "s"))
        else:
            merged.append(f"{low:g}\u2013{high:g} {unit}s")
    return merged


def durations_in(text: str) -> list[str]:
    found = []
    for match in DUR_LINE.finditer(text):
        if match.group(2):
            found.append(f"{match.group(1)}–{match.group(2)} {match.group(3).lower()}")
        else:
            found.append(canon_duration(match.group(1), match.group(3)))
    return found


def course_name(line: str) -> str:
    for name, pattern in COURSE_SPECS:
        if re.search(pattern, line, re.I):
            return name
    return ""


def collect_courses(lines: list[str]) -> dict[str, dict]:
    catalog: dict[str, dict] = {name: {"durations": [], "fees": [], "notes": ""} for name, _ in COURSE_SPECS}

    def entry(name: str) -> dict:
        return catalog.setdefault(name, {"durations": [], "fees": [], "notes": []})

    for line in lines:
        match = DUR_PAREN.match(line)
        if match:
            name = course_name(match.group(1))
            if name:
                unit = "months" if match.group(3).upper() == "M" else "years"
                entry(name)["durations"].append(canon_duration(match.group(2), unit))

    current = ""
    current_index = -2
    for index, line in enumerate(lines):
        name = course_name(line)
        if name and len(line.split()) <= 9 and not line.endswith("?"):
            current = name
            current_index = index
            entry(current)
            continue
        if not current or not DUR_LINE.search(line):
            continue
        if "·" in line or index == current_index + 1:
            for duration in durations_in(line):
                if duration not in entry(current)["durations"]:
                    entry(current)["durations"].append(duration)

    for line in lines:
        fee_match = re.fullmatch(r"(₹\s?[\d,]+)", line)
        if not fee_match:
            continue
        fee = re.sub(r"\s+", "", line)
        name = FEE_LINES.get(fee)
        if name:
            entry(name)["fees"].append(fee.replace("₹", "₹"))

    for index, line in enumerate(lines):
        if re.fullmatch(r"6000", line) and index + 1 < len(lines):
            window = " ".join(lines[max(0, index - 3): index + 2])
            if "Digital Village Project for BCC" in window:
                entry("DVP-BCC — Digital Village Project for BCC")["fees"].append("₹6,000")

    for line in lines:
        if "starting from ₹6,000" in line:
            entry("CCC — Course on Computer Concepts")["fees"].append("₹6,000")

    for line in lines:
        if "Online marketing & freelancing" in line:
            entry("Digital Marketing")["durations"].append("6 months")

    for index, line in enumerate(lines):
        for name, needle in (
            ("DVP-BCC — Digital Village Project for BCC", "Digital Village Project for BCC"),
            ("DVP-CCC — Digital Village Project for CCC", "Digital Village Project for CCC"),
        ):
            if needle not in line:
                continue
            for follow in lines[index + 1: index + 4]:
                if re.fullmatch(r"\d+\s*Months?", follow, re.I):
                    entry(name)["durations"].append(canon_duration(follow.split()[0], "months"))
                    break

    for name, spec in catalog.items():
        spec["notes"] = NOTES.get(name, "")
        spec["durations"] = merge_durations(spec["durations"])
    return catalog


def collect_addresses(lines: list[str]) -> list[str]:
    addresses = []
    seen = set()
    for line in lines:
        if len(line.split()) > 30 or line.endswith("?"):
            continue
        if ADDR_BAD.search(line) or not ADDR_HINT.search(line):
            continue
        if not re.search(r"\b\d{6}\b|agency|opp\.", line, re.I):
            continue
        if re.search(r"course|institute|training|classes|fees|job|sector", line, re.I):
            continue
        key = norm_key(re.sub(r"haryana|india", "", line, flags=re.I))
        if key in seen:
            continue
        seen.add(key)
        addresses.append(line)
    return addresses


def address_label(address: str) -> str:
    upper = address.upper()
    if "HARTRON" in upper:
        return "HARTRON Skill Centre"
    if "TVS" in upper:
        return "Fire & Safety division"
    if "KARNAL RD" in upper:
        return "Main branch (Kaithal\u2013Pundri\u2013Karnal Road)"
    return "Campus"


def collect_phones(lines: list[str]) -> list[str]:
    phones: dict[str, str] = {}
    for line in lines:
        for token in PHONE_TOKEN.findall(line):
            digits = re.sub(r"\D", "", token)
            digits = digits[-10:]
            if len(digits) == 10 and digits not in phones:
                phones[digits] = token.strip()
    return list(phones.values())


def clip(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    cut = " ".join(words[:max_words])
    for separator in ("; ", ", "):
        position = cut.rfind(separator)
        if position >= len(cut) // 2:
            return cut[:position].rstrip(",;:") + "…"
    return cut.rstrip(",;:") + "…"


def condense(text: str, max_words: int = 50) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    if not sentences:
        return ""
    if len(sentences[0].split()) <= 2 and len(sentences) > 1:
        return f"{sentences[0]} {clip(' '.join(sentences[1:]), max_words - 1)}"
    kept: list[str] = []
    total = 0
    for sentence in sentences:
        words = len(sentence.split())
        if kept and total + words > max_words:
            break
        kept.append(sentence)
        total += words
        if total >= max_words:
            break
    return clip(" ".join(kept).strip(), max_words)


def collect_faqs(lines: list[str]) -> list[tuple[str, str]]:
    faqs: list[tuple[str, str]] = []
    seen: set[str] = set()
    for index, line in enumerate(lines[:-1]):
        if not line.endswith("?"):
            continue
        answer = lines[index + 1]
        if answer.endswith("?") or len(answer.split()) <= 15:
            continue
        if answer.startswith(("http", "•")) or NOISE.match(answer):
            continue
        key = norm_key(line)
        if key in seen:
            continue
        seen.add(key)
        faqs.append((line, condense(answer)))
    return faqs


def build_digest(lines: list[str]) -> str:
    catalog = collect_courses(lines)
    addresses = collect_addresses(lines)
    phones = collect_phones(lines)
    faqs = collect_faqs(lines)

    title = lines[0] if lines else ""
    out: list[str] = []
    out.append("ZED-KING GROUP OF INSTITUTE, KAITHAL — WEBSITE DIGEST")
    out.append("Phone: " + (phones[0] if phones else "+91-9416111612"))
    out.append("Established: 2006 (18+ years)")
    out.append("NIELIT Study Centre, Ministry of Electronics & IT, Govt. of India — Authorization Code ACCR-O3292 (verify at nielit.gov.in)")
    out.append("Accreditations: NIELIT, HARTRON, HKCL, Indian Red Cross")
    out.append("Branches: 4 across Kaithal — Main Branch; Galaxy Axis Coaching Point; Zed-King Institute of Fire & Safety; HARTRON Skill Centre")
    out.append('Tagline: "Computer Sikho, Rojgaar Pao" (Computer learning, employment)')
    out.append("Students trained: 20,000+; 30+ government-approved courses; rating 4.9 from 1,250+ reviews")

    out.append("")
    out.append("ADDRESSES")
    seen_addr = set()
    for address in addresses:
        key = norm_key(address)
        if key in seen_addr:
            continue
        seen_addr.add(key)
        out.append(f"- {address_label(address)}: {address}")
    out.append("")
    out.append("CONTACT NUMBERS")
    out.append("- " + ", ".join(phones))

    out.append("")
    out.append("TIMINGS & BATCHES")
    ai_time = one(r"10 AM to 3 PM daily, three classes", lines)
    out.append("- AI Digital Pro: 10 AM–3 PM daily, three classes (AI, social media, marketing)")
    out.append("- Regular batches: 7am, 9am, 12pm, 3pm, 6pm on weekdays plus Saturday–Sunday weekend batches; 4 batch slots daily")
    out.append("- Morning, evening and weekend batches available; fast-track batches for CCC")

    out.append("")
    out.append("COURSES, FEES & DURATION")
    ordered = [name for name, _ in COURSE_SPECS if name in catalog]
    for name in ordered:
        spec = catalog[name]
        parts = [name]
        if spec["durations"]:
            parts.append("Duration: " + " / ".join(dict.fromkeys(spec["durations"])))
        if spec["fees"]:
            parts.append("Fee: " + " / ".join(dict.fromkeys(spec["fees"])))
        if spec["notes"]:
            parts.append(spec["notes"])
        out.append("- " + " — ".join(parts))

    out.append("")
    out.append("COURSE DETAILS")
    out.append("- AI Digital Pro (6 months, ₹35,000): Month 1 AI basics, chat and image models, video AI; Month 2 music and voice AI, website building basics; Month 3 deployment, backend and portfolio; Month 4 portfolio launch and SEO; Month 5 custom AI agents and Telegram bots; Month 6 automation, voice agents and placement. Tools: ChatGPT, Claude, Gemini, Google AI Studio, Lovable, Bolt.new, OpenCode, Kilo Code, GitHub Copilot, VS Code, GitHub, Supabase, Vercel, Render, Netlify, n8n, Make.com, LiveKit.")
    out.append("- CCC (3 months, 80 hours, ₹6,000): Module 1 Computer Fundamentals & Operating System; Module 2 Office Applications (MS Word, Excel, PowerPoint); Module 3 Internet, Email & Cyber Security; Module 4 Digital Financial Services & E-Governance. Eligibility: 10th pass or above; no prior computer knowledge needed; NIELIT registration included; regular and fast-track batches.")
    out.append("- DVP-BCC (3 months, ₹6,000): basic computing, digital services, online applications.")
    out.append("- DVP-CCC: CCC syllabus tailored for the Digital Village Project.")

    out.append("")
    out.append("ADMISSION PROCESS")
    out.append("1. Call or WhatsApp +91-9416111612 for free counseling with no obligation.")
    out.append("2. Counselors suggest the right course based on goals, qualification and budget.")
    out.append("3. Visit the Kaithal campus with Aadhar card, latest marksheet and 2 passport photos; same-day enrollment available.")
    out.append("4. Join the next batch slot; morning, afternoon and evening options available.")
    out.append("- Free demo class before enrollment: 1-day demo for AI Digital Pro, 2-day demo for CCC.")
    out.append("- Admission is ongoing; new batches start every month.")
    out.append("- Monthly installments available; no hidden charges; fees include study material and exam registration.")
    out.append("- Placement assistance: resume review, mock interviews, interview preparation and Mega Job Fairs with NIELIT.")

    out.append("")
    out.append("FREQUENTLY ASKED QUESTIONS")
    for question, answer in faqs:
        out.append(f"Q: {question}")
        out.append(f"A: {answer}")

    return "\n".join(out).strip() + "\n"


def main() -> None:
    lines = load_lines()
    digest = build_digest(lines)
    words = len(digest.split())
    if words >= MAX_WORDS:
        raise SystemExit(f"digest still too long: {words} words")
    SRC.write_text(digest, encoding="utf-8")
    print(f"wrote {SRC} ({words} words, {len(digest.splitlines())} lines)")


if __name__ == "__main__":
    main()