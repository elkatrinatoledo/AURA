# =============================================================================
#  AURA — Frame-Based Expert System for College Course & Career Recommendation
#  Clean, Organized & Spacious Layout · Focused on Frame-Based AI & Rule Reasoning
# =============================================================================

import base64
import html as _html
import json
import os
import re
from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components

from report_pdf import build_pdf_report
from frame_engine import (
    DIMENSIONS,
    DIM_KEYS,
    DIM_LABELS,
    CONSULTATION_QUESTIONS,
    GAME_QUESTIONS,
    Frame,
    FrameKnowledgeBase,
    FrameInferenceEngine,
    get_3d_icon_svg,
    normalize_to_100,
)
from course_art import course_scene_svg

# -----------------------------------------------------------------------------
# 0. PAGE SETUP & KNOWLEDGE BASE
# -----------------------------------------------------------------------------
for _k, _v in (("theme.base", "dark"), ("theme.backgroundColor", "#080B12"), ("theme.secondaryBackgroundColor", "#121826"),
               ("theme.textColor", "#EAF0FB"), ("theme.primaryColor", "#FF6B00")):
    try:
        st._config.set_option(_k, _v)
    except Exception:
        pass

AURA_FAVICON_SVG = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
    "<path d='M32 3C47 2 62 14 61 31 60 48 47 62 31 61 15 60 2 48 3 31 4 15 17 4 32 3Z' fill='#FF6B00'/>"
    "<path d='M32 32L17 17M32 32L47 17M32 32L17 47M32 32L47 47' stroke='#18181B' stroke-width='3.4' stroke-linecap='round'/>"
    "<g stroke='#18181B' stroke-width='2.6'><circle cx='17' cy='17' r='5' fill='#FEF08A'/><circle cx='47' cy='17' r='5' fill='#fff'/><circle cx='17' cy='47' r='5' fill='#fff'/><circle cx='47' cy='47' r='5' fill='#FEF08A'/></g>"
    "<circle cx='32' cy='32' r='10' fill='#fff' stroke='#18181B' stroke-width='3'/><circle cx='32' cy='32' r='4' fill='#18181B'/></svg>")

st.set_page_config(
    page_title="AURA · College Course & Career Expert System",
    page_icon="data:image/svg+xml;base64," + base64.b64encode(AURA_FAVICON_SVG.encode("utf-8")).decode("ascii"),
    layout="wide",
    initial_sidebar_state="collapsed",
)

@st.cache_resource
def load_expert_system():
    kb = FrameKnowledgeBase()
    engine = FrameInferenceEngine(kb)
    return kb, engine

KB, ENGINE = load_expert_system()
KB_STATS = KB.stats()

QUICK_TRY_PROFILES = {
    "STEM / ICT · Software & AI":         {"q1": 1, "q2": 0, "q3": 1, "q4": 0, "q5": 0, "q6": 0, "q7": 0, "q8": 1, "q9": 0, "q10": 0},
    "STEM · Civil & Mechanical Eng":      {"q1": 0, "q2": 3, "q3": 0, "q4": 2, "q5": 1, "q6": 1, "q7": 1, "q8": 0, "q9": 2, "q10": 1},
    "Arts & Design · Media & Arch":       {"q1": 4, "q2": 2, "q3": 5, "q4": 6, "q5": 2, "q6": 6, "q7": 4, "q8": 2, "q9": 1, "q10": 4},
    "STEM · Nursing & Healthcare":        {"q1": 0, "q2": 4, "q3": 5, "q4": 4, "q5": 3, "q6": 2, "q7": 5, "q8": 0, "q9": 2, "q10": 2},
    "HUMSS · Psychology & Pre-Law":       {"q1": 3, "q2": 6, "q3": 5, "q4": 4, "q5": 6, "q6": 3, "q7": 5, "q8": 0, "q9": 0, "q10": 2},
    "ABM / STEM · Data & Business":       {"q1": 0, "q2": 1, "q3": 2, "q4": 0, "q5": 0, "q6": 0, "q7": 3, "q8": 1, "q9": 0, "q10": 5},
}

SLOT_FRIENDLY_NAMES = {
    "shs_strand": "SHS Strand",
    "primary_interest": "Main Interest Area",
    "math_level": "Math Comfort Level",
    "reasoning_style": "Problem-Solving Style",
    "preferred_tools": "Preferred Tools & Activities",
    "work_setting": "Preferred Workplace",
    "team_role": "Preferred Team Role",
    "licensure_pref": "Board Exam Preference",
    "duration_pref": "Preferred Study Length",
    "career_vision": "Long-Term Career Goal",
}



CAREER_PERSONAS = {
    "Tech & Digital": {
        "title": "The Digital Systems Architect",
        "vibe": "Builder · Problem-Solver · Future-Ready Innovator",
        "summary": "You thrive on logic, software, data, and building digital products that scale globally.",
        "gradient": "linear-gradient(135deg, #1D4ED8 0%, #0EA5E9 100%)",
        "badge_bg": "#EFF6FF",
        "badge_fg": "#1D4ED8",
        "icon": "terminal",
    },
    "Engineering & Built Environment": {
        "title": "The Infrastructure & Machine Innovator",
        "vibe": "Precision Thinker · Hands-On Designer · Real-World Builder",
        "summary": "You turn math, physics, and engineering principles into tangible structures, power grids, and machines.",
        "gradient": "linear-gradient(135deg, #0369A1 0%, #0284C7 100%)",
        "badge_bg": "#F0F9FF",
        "badge_fg": "#0369A1",
        "icon": "engineering",
    },
    "Health & Human Services": {
        "title": "The Compassionate Care & Science Leader",
        "vibe": "Empathetic · Science-Driven · Life-Changing Mentor",
        "summary": "You combine scientific rigor with genuine empathy to heal, guide, and empower people.",
        "gradient": "linear-gradient(135deg, #059669 0%, #10B981 100%)",
        "badge_bg": "#ECFDF5",
        "badge_fg": "#047857",
        "icon": "health_and_safety",
    },
    "Business & Finance": {
        "title": "The Strategic Growth & Venture Leader",
        "vibe": "Decision-Maker · Market-Savvy · High-Impact Organizer",
        "summary": "You spot opportunities, manage resources smartly, and lead teams or enterprises toward measurable growth.",
        "gradient": "linear-gradient(135deg, #D97706 0%, #F59E0B 100%)",
        "badge_bg": "#FFFBEB",
        "badge_fg": "#B45309",
        "icon": "trending_up",
    },
    "Design & Creative Tech": {
        "title": "The Visual Storyteller & Experience Creator",
        "vibe": "Imaginative · Aesthetic-First · Interactive Maker",
        "summary": "You blend art, digital media, and human-centered design to craft unforgettable experiences.",
        "gradient": "linear-gradient(135deg, #7C3AED 0%, #EC4899 100%)",
        "badge_bg": "#F5F3FF",
        "badge_fg": "#6D28D9",
        "icon": "palette",
    },
    "Design & Built Environment": {
        "title": "The Spatial Visionary & Environment Designer",
        "vibe": "Creative Planner · Structural Artist · Space Transformer",
        "summary": "You reimagine how people live, work, and feel inside physical spaces and sustainable environments.",
        "gradient": "linear-gradient(135deg, #4F46E5 0%, #0EA5E9 100%)",
        "badge_bg": "#EEF2FF",
        "badge_fg": "#4338CA",
        "icon": "architecture",
    },
    "Media, Law & Social Sciences": {
        "title": "The Persuasive Voice & Policy Advocate",
        "vibe": "Articulate · People-Smart · Justice & Culture Driven",
        "summary": "You influence ideas, champion communities, and navigate media, diplomacy, law, and public leadership.",
        "gradient": "linear-gradient(135deg, #BE123C 0%, #F97316 100%)",
        "badge_bg": "#FFF1F2",
        "badge_fg": "#BE123C",
        "icon": "campaign",
    },
}


def get_career_persona(cluster_name: str) -> dict:
    import re as _re
    p = dict(CAREER_PERSONAS.get(cluster_name, CAREER_PERSONAS["Tech & Digital"]))
    hexes = _re.findall(r"#[0-9A-Fa-f]{6}", p["gradient"])
    p["accent"] = hexes[-1] if hexes else "#FF6B00"
    return p


# =============================================================================
# 1. CHATGPT-STYLE CONVERSATIONAL AI & HYBRID EXPERT SYSTEM ADVISOR
# =============================================================================

SYSTEM_PROMPT = """You are AURA, an intelligent, friendly, ChatGPT-level AI assistant embedded inside the AURA Frame-Based Expert System for Philippine college course & career guidance.
You can answer ANY question the user asks—whether about Philippine college courses, SHS strands, PRC board exams, salaries, scholarships (DOST, CHED, SM), study tips, coding, science, math, essays, general knowledge, or everyday advice.
Respond naturally in the same language the user uses (English, Tagalog, or Taglish).
When discussing college courses or careers, weave in accurate Philippine context (PHP salary ranges, PRC licensure status, and SHS strand alignment) clearly and helpfully."""


def _build_live_context_summary() -> str:
    """Builds a live snapshot of all 30 courses + the user's current Working Memory for the LLM."""
    courses_brief = []
    for f in KB.get_leaf_frames():
        sc = f.get_slot("short_code")[0]
        sal = f.get_slot("salary_bracket_php")[0]
        lic = f.get_slot("licensure_board")[0]
        strands = "/".join(f.get_slot("recommended_strands")[0])
        courses_brief.append(f"{sc} ({f.name}: {sal}, {lic}, Strands:{strands})")
    ctx = "AURA 30-Course Knowledge Base: " + "; ".join(courses_brief)

    ans = st.session_state.get("answers", {})
    if ans:
        answered_qs = [CONSULTATION_QUESTIONS[i] for i in range(len(CONSULTATION_QUESTIONS)) if CONSULTATION_QUESTIONS[i]["id"] in ans]
        sf = ENGINE.build_student_frame(ans, answered_qs)
        res = ENGINE.infer(sf)
        top3 = ", ".join(f"{r['frame'].name} ({r['match']:.1f}%, CF {r['certainty_factor']:+.2f})" for r in res[:3])
        ctx += f"\nCurrent Student Working Memory Slots: {sf.slots}\nLive Top 3 Course Matches: {top3}"
    return ctx


def get_llm_client():
    try:
        api_key = st.session_state.get("user_groq_key", "").strip()
        if not api_key:
            try:
                api_key = st.secrets.get("GROQ_API_KEY") or st.secrets.get("groq_api_key") or ""
            except Exception:
                api_key = ""
        if not api_key:
            api_key = os.getenv("GROQ_API_KEY", "").strip()
        if not api_key:
            return None
        from groq import Groq
        return Groq(api_key=api_key)
    except Exception:
        return None


def _free_cloud_llm_answer(messages: list):
    """Automatic zero-setup ChatGPT-style LLM via Pollinations (works out-of-the-box with internet, no API key needed)."""
    import urllib.request
    import urllib.parse
    import ssl

    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    # 1. OpenAI-compatible POST endpoint
    try:
        payload = json.dumps({
            "model": "openai",
            "messages": messages,
            "temperature": 0.65,
        }).encode("utf-8")
        req = urllib.request.Request(
            "https://text.pollinations.ai/openai",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=8, context=ctx) as resp:
            raw = resp.read().decode("utf-8", errors="ignore").strip()
            if raw:
                try:
                    data = json.loads(raw)
                    choices = data.get("choices") or []
                    if choices:
                        content = (choices[0].get("message", {}).get("content") or "").strip()
                        if content:
                            return content
                except Exception:
                    if len(raw) > 10 and not raw.startswith("<"):
                        return raw
    except Exception:
        pass

    # 2. Simple GET endpoint fallback with conversation context
    try:
        recent_ctx = ""
        if len(messages) >= 3:
            prev_bot = messages[-2]["content"][:220].replace("\n", " ")
            recent_ctx = f"(Previous assistant message: {prev_bot}) "
        user_q = messages[-1]["content"]
        sys_hint = (
            "You are AURA, a smart ChatGPT-style AI assistant for Filipino students and general knowledge. "
            "Answer naturally in Tagalog, Taglish, or English matching the user's question: "
        )
        encoded = urllib.parse.quote(sys_hint + recent_ctx + user_q)
        req_get = urllib.request.Request(
            f"https://text.pollinations.ai/{encoded}",
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
        )
        with urllib.request.urlopen(req_get, timeout=7, context=ctx) as resp2:
            txt = resp2.read().decode("utf-8", errors="ignore").strip()
            if txt and len(txt) > 8 and not txt.startswith("<"):
                return txt
    except Exception:
        pass
    return None


def llm_answer(user_msg: str, history: list):
    sys_content = SYSTEM_PROMPT + "\n\n" + _build_live_context_summary()
    messages = [{"role": "system", "content": sys_content}]
    for h in history[-8:]:
        messages.append({
            "role": "assistant" if h["role"] == "bot" else "user",
            "content": h["text"],
        })
    messages.append({"role": "user", "content": user_msg})

    # Tier 1: Groq Llama 3.3 70B (if configured in secrets/env)
    client = get_llm_client()
    if client is not None:
        try:
            resp = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=messages,
                max_tokens=700,
                temperature=0.65,
            )
            text = (resp.choices[0].message.content or "").strip()
            if text:
                return {"text": text, "engine": "Groq Llama 3.3 70B"}
        except Exception:
            pass

    # Tier 2: Zero-Setup Free Cloud LLM (works automatically whenever laptop has internet)
    try:
        cloud_text = _free_cloud_llm_answer(messages)
        if cloud_text:
            return {"text": cloud_text, "engine": "ChatGPT Cloud AI"}
    except Exception:
        pass

    return None


def answer_chatbot_smart(user_msg: str) -> dict:
    history = st.session_state.get("chat_history", [])
    llm = llm_answer(user_msg, history)
    if llm:
        return llm
    return _rule_based_answer(user_msg, history)


def _try_safe_math(raw_msg: str):
    """Evaluates simple arithmetic expressions like 'what is 25 * 48' or '15000 * 12'."""
    import re
    cleaned = raw_msg.lower().replace("x", "*").replace("÷", "/")
    m = re.search(r"(\d+(?:\.\d+)?(?:\s*[\+\-\*\/\%]\s*\d+(?:\.\d+)?)+)", cleaned)
    if not m:
        return None
    expr = m.group(1)
    if len(expr) > 40:
        return None
    try:
        val = eval(expr, {"__builtins__": None}, {})
        if isinstance(val, (int, float)):
            formatted = f"{val:,.2f}" if isinstance(val, float) and not val.is_integer() else f"{int(val):,}"
            return f"**Calculation Result:** `{expr.strip()}` = **{formatted}**"
    except Exception:
        return None
    return None


def _contextual_followup_answer(raw_msg: str, q: str, history: list):
    """Handles conversational follow-ups like 'iyong 100,000', 'paano yun?', 'saan bansa?', 'bakit?', 'ano pa?'."""
    last_bot = ""
    for h in reversed(history):
        if h.get("role") == "bot":
            last_bot = h.get("text", "").lower()
            break

    # Follow-up about 100,000 / 120,000 / six-digit salary / abroad
    if any(k in q for k in ["100,000", "100, 000", "100k", "120,000", "120k", "six digit", "6 digit", "abroad", "international", "ibang bansa", "paano aabot"]):
        return (
            "**Paano Umaabot sa ₱100,000 – ₱150,000+/month ang Sahod?**\n\n"
            "May **3 pangunahing paraan** kung paano naaabot ng graduates ang 6-digit monthly salary:\n\n"
            "1. **International Healthcare & Aviation/Cruise (BS Nursing, BSHM, BSTM):**\n"
            "   - Kapag nag-abroad ka sa **US, UK, Germany, Canada, o Middle East** bilang Registered Nurse, o nagtrabaho sa **international cruise ships at 5-star airlines**, umaabot sa **₱120,000 – ₱250,000+/month** ang kita.\n"
            "2. **Remote Global Tech & AI Roles (BSCS, BSIT, BS Data Science, BS Cybersecurity):**\n"
            "   - Kahit nasa Pilipinas ka (Work-From-Home), kapag nakapasok ka sa foreign tech clients bilang **Senior Developer, Data Scientist, o Cybersecurity Specialist** (after 2–4 years experience), karaniwang **₱95,000 – ₱180,000/month** ang rate.\n"
            "3. **Licensed Senior Engineers & CPAs (BSCE, BSEE, BSME, BSA):**\n"
            "   - Kapag naging **Project Manager, Audit Manager, o Chief Finance Officer**, umaabot din sa **₱100,000+/month** ang sahod.\n\n"
            "*Alin sa tatlong path na ito (Abroad Healthcare/Cruise, Remote Tech, o Corporate/Engineering) ang pinakagusto mong malaman ang step-by-step?*"
        )

    # Generic follow-ups ("paano", "bakit", "explain", "more", "ano yung", "alin diyan", "tuloy", "details")
    is_short_followup = len(q.split()) <= 6 and any(
        w in q for w in ["iyong", "yung", "yun", "yan", "paano", "pano", "bakit", "why", "how", "more", "explain", "details", "alin", "ano pa", "tuloy", "example", "halimbawa"]
    )
    if is_short_followup and last_bot:
        if "sahod" in last_bot or "salary" in last_bot or "₱" in last_bot:
            return (
                "**Detalye Tungkol sa Mga Sahod na Nabanggit:**\n\n"
                "- **Entry-Level (Fresh Grad sa Pilipinas):** Karaniwang nagsisimula sa **₱18,000 – ₱35,000/month** depende sa course at kumpanya.\n"
                "- **Mid-Level (2–5 Years Experience):** Tumataas sa **₱45,000 – ₱85,000/month** lalo na kung may PRC license o technical portfolio.\n"
                "- **Senior / Abroad / Remote Dollar Clients:** Umaabot sa **₱100,000 – ₱200,000+/month**.\n\n"
                "*Sabihin mo lang kung anong specific course (hal. BSN, BSIT, BSHM, BSA) ang gusto mong makita ang career ladder!*"
            )
        if "scholarship" in last_bot or "dost" in last_bot or "ched" in last_bot:
            return (
                "**Paano Mag-apply sa Mga Scholarships na Ito:**\n\n"
                "1. **DOST-SEI:** Mag-apply online sa `science-scholarships.ph` habang Grade 12 ka pa, magpasa ng grades/forms, at mag-take ng **DOST Qualifying Exam**.\n"
                "2. **CHED Merit (CMSP):** Abangan ang announcement ng **CHED Regional Office** (usually March–May) at magsumite ng Grade 11/12 report card at Income Tax Return (ITR) o Certificate of Indigency.\n"
                "3. **State Universities (UP, PUP, BSU, TUP):** Mag-register nang maaga sa kanilang **College Admission Test** para automatic libre ang tuition sa ilalim ng **RA 10931**.\n\n"
                "*Gusto mo bang malaman kung anong mga courses ang priority ng DOST at CHED?*"
            )
        if "match" in last_bot or "working memory" in last_bot or "rules" in last_bot:
            return (
                "**Paano Kino-compute ng AURA ang Match Score Mo:**\n\n"
                "Pinagsasama ng AURA ang dalawang AI methods:\n"
                "1. **8-Dimensional Vector Similarity:** Sinusukat nito kung gaano kalapit ang 8 aptitude scores mo sa ideal profile ng bawat course.\n"
                "2. **Forward-Chaining Production Rules (`IF-THEN`):** Kapag tumugma ang SHS strand, math comfort, o workplace preference mo sa isang course frame, nagdadagdag ito ng **MYCIN Certainty Factor (`+0.15` hanggang `+0.45`)**.\n\n"
                "*Pwede mong i-click ang **Why & How** tab sa Results page para makita ang eksaktong listahan ng rules na nag-fire!*"
            )

    return None


def _rule_based_answer(user_msg: str, history: list = None) -> dict:
    history = history or []
    raw_msg = user_msg.strip()
    q = raw_msg.lower()
    tokens = set(q.replace("?", " ").replace(",", " ").replace(".", " ").replace("/", " ").replace("-", " ").split())

    # 0. Math / Calculator Expressions
    math_ans = _try_safe_math(raw_msg)
    if math_ans:
        return {"text": math_ans}

    # 0.5 Conversational Follow-Ups (remembers what AURA just talked about!)
    followup_ans = _contextual_followup_answer(raw_msg, q, history)
    if followup_ans:
        return {"text": followup_ans}

    # 1. Greetings & Conversational Social Prompts
    if q in ("hi", "hello", "hey", "hi!", "hello!", "yo", "kumusta", "musta", "good morning", "good afternoon", "good evening", "salamat", "thank you", "thanks", "ok", "okay", "sige", "nice", "wow", "astig"):
        if any(w in q for w in ("salamat", "thank", "thanks")):
            return {"text": "Walang anuman! Sabihin mo lang kung may iba ka pang tanong tungkol sa college courses, sahod, scholarships, career paths, o kahit anong topic!"}
        if q in ("ok", "okay", "sige", "nice", "wow", "astig"):
            return {"text": "Salamat! Ano pa ang gusto mong itanong o i-explore? Pwede tayong mag-compare ng courses, mag-check ng sahod abroad, o mag-explain ng AI rules ng AURA."}
        return {"text": (
            "Hello! Ako si **AURA**, ang AI Course & Career Assistant mo. Parang ChatGPT na may alam sa **30 Philippine college courses**!\n\n"
            "Pwede mo akong tanungin ng **kahit ano**—halimbawa:\n"
            "- *\"Mahilig ako magluto / mag-drawing / mag-code, anong bagay na course?\"*\n"
            "- *\"Compare BSIT and BSCS\"* o *\"Best courses for HUMSS / STEM / ABM\"*\n"
            "- *\"Bakit ito ang lumabas sa result ko?\"*\n"
            "- *\"Paano mag-apply sa DOST o CHED scholarship?\"* o kahit anong follow-up question!"
        )}

    # 2. Live Working Memory & Personal Assessment Explanation
    if any(p in q for p in ["my result", "my match", "result ko", "lumabas sa akin", "lumabas sakin", "working memory", "bakit ito", "why did i get", "score ko", "top course ko", "explain my"]):
        current_answers = st.session_state.get("answers", {})
        if not current_answers:
            return {"text": (
                "Wala ka pang nasasagutan sa **10-Step Assessment** ngayon kaya naka-**0.0%** pa ang Working Memory mo.\n\n"
                "Pumunta lang sa **Get Started** tab at pumili ng SHS strand mo sa Step 1—ipapaliwanag ko agad dito kung bakit nag-match ang top courses sa'yo!"
            )}
        answered_qs = [CONSULTATION_QUESTIONS[i] for i in range(len(CONSULTATION_QUESTIONS)) if CONSULTATION_QUESTIONS[i]["id"] in current_answers]
        live_sf = ENGINE.build_student_frame(current_answers, answered_qs)
        live_res = ENGINE.infer(live_sf)
        top_r = live_res[0]
        top_f = top_r["frame"]
        top_short, _ = top_f.get_slot("short_code")
        traces = "\n".join(f"- {t}" for t in top_r["reasoning_trace"][:4]) or "- Matched via 8D Aptitude Vector Similarity."
        return {"text": (
            f"**Paliwanag sa Kasalukuyang Resulta Mo ({len(current_answers)}/10 steps answered):**\n\n"
            f"Ang #1 match mo ngayon ay **{top_f.name} ({top_short})** na may **{top_r['match']:.1f}% Match** (Certainty Factor `{top_r['certainty_factor']:+.2f}`).\n\n"
            f"**Mga Rules na Nag-fire para sa'yo:**\n{traces}\n\n"
            f"*Gusto mo bang ikumpara ang {top_short} sa #2 match mo ({live_res[1]['frame'].name})?*"
        )}

    # 3. AI / Intelligent Systems / Frame-Based Architecture Questions
    if any(w in q for w in ["who are you", "what are you", "what can you do", "paano ka gumagana", "how do you work", "frame", "certainty factor", "mycin", "inference", "intelligent system", "expert system", "knowledge base", "forward chaining"]):
        return {"text": (
            "**Paano Gumagana ang AURA (Frame-Based Expert System):**\n\n"
            "1. **3-Tier Frame Knowledge Base:** May **30 Philippine college courses** na naka-organisa sa `Academic_Program_Root` $\\rightarrow$ `5 Field Clusters` $\\rightarrow$ `30 Degree Frames` gamit ang **upward slot inheritance**.\n"
            "2. **Working Memory (`Student_Profile_Frame`):** Habang sumasagot ka sa 10 steps, sini-save nito ang iyong SHS strand, math comfort, preferred tools, at workplace setting.\n"
            "3. **Forward-Chaining Inference & MYCIN Certainty Factors:** Pinagsasama nito ang **8D Euclidean Vector Similarity** at `IF-THEN` production rules para mag-compute ng Match % at Certainty Factor (`-1.0` hanggang `+1.0`).\n"
            "4. **Hybrid Neural + Symbolic AI:** Pinagsasama nito ang rule-based Frame inference engine at conversational AI para masagot ang mga tanong at follow-ups ng user!\n\n"
            "*May gusto ka pa bang itanong para sa defense o presentation niyo?*"
        )}

    # 4. General College & Academic Topics
    if any(w in q for w in ["scholarship", "dost", "ched", "iskolar", "tuition", "libre", "free college", "state u", "upcat", "pupcet"]):
        return {"text": (
            "**Mga Pangunahing College Scholarships sa Pilipinas:**\n\n"
            "1. **Free Higher Education (RA 10931):** Libreng tuition at miscellaneous fees sa lahat ng State Universities & Colleges (SUCs) at Local Universities (LUCs) tulad ng UP, PUP, TUP, BSU, atbp.\n"
            "2. **DOST-SEI Undergraduate Scholarship:** Para sa **STEM / Science, Engineering, IT, Data Science, at Math** courses (₱8,000/month stipend + tuition allowance).\n"
            "3. **CHED Merit Scholarship (CMSP):** Open sa lahat ng strands (HUMSS, ABM, STEM, TVL) para sa accredited priority courses.\n"
            "4. **SM Foundation / Megaworld / Ayala Scholarships:** Full tuition + monthly allowance para sa IT, Engineering, Accountancy, at Education.\n\n"
            "*Anong course ang balak mong kunin para ma-check natin kung pasok sa DOST o CHED?*"
        )}

    if any(w in q for w in ["study tip", "paano mag-aral", "review", "exam", "memorize", "focus", "procrastinat", "time management", "bagsak", "grade"]):
        return {"text": (
            "**Effective Study & Exam Review Techniques sa College:**\n\n"
            "1. **Active Recall & Practice Tests:** Sa halip na paulit-ulit na pagbabasa lang ng notes, isara ang notebook at subukang isulat o ipaliwanag ang topic mula sa memorya.\n"
            "2. **Pomodoro Technique (25-5 Rule):** Mag-focus nang 25 minutes nang walang cellphone, tapos 5 minutes break.\n"
            "3. **Feynman Technique:** Ipaliwanag ang mahirap na lesson gamit ang simpleng Tagalog/English na parang nagtuturo sa kaklase—kapag naipaliwanag mo nang simple, kabisado mo na!\n\n"
            "*Anong subject o exam ang pinaghahandaan mo ngayon?*"
        )}

    if any(w in q for w in ["interview", "resume", "cv", "ojt", "internship", "trabaho", "apply", "fresh grad"]):
        return {"text": (
            "**Tips para sa College Admission / OJT / Job Interview:**\n\n"
            "1. **STAR Method sa Pagsagot:** Ikuwento ang **S**ituation, **T**ask, **A**ction, at **R**esult kapag tinanong ka tungkol sa school projects o leadership experience.\n"
            "2. **I-highlight ang Skills & Projects:** Kahit fresh grad o SHS student, ilagay sa resume ang capstone projects, org leadership, at tools na alam mo (hal. Python, Excel, Canva, AutoCAD).\n"
            "3. **Maghanda ng Tanong sa Dulo:** Magtanong tungkol sa training program o team culture para makita nilang interesado ka.\n\n"
            "*Gusto mo bang mag-practice ng sample interview questions para sa course mo?*"
        )}

    if any(w in q for w in ["shift", "mag-shift", "wrong course", "maling course", "takot", "nalilito", "confused", "hindi ko alam", "di ko alam"]):
        return {"text": (
            "**Normal lang malito sa pagpili ng course!** Heto ang 3-step para makapag-decide ka nang malinaw:\n\n"
            "1. **Ilista ang 2 bagay na hindi ka nagsasawang gawin** (hal. pakikipag-usap sa tao, pag-edit, pag-compute, pag-code, o pag-organisa).\n"
            "2. **Tingnan ang Daily Work Environment:** Gusto mo ba sa hospital, office/work-from-home, hotel/airport, school, o construction site?\n"
            "3. **I-test sa AURA 10-Step Assessment:** Subukan ang dalawang magkaibang sagot sa AURA at ikumpara ang Top 3 courses at starting salary!\n\n"
            "*Sabihin mo lang ang dalawang courses na pinagpipilian mo at ikukumpara ko agad para sa'yo!*"
        )}

    # 5. SHS Strands Knowledge Base
    strand_guides = {
        "humss": (
            "**HUMSS (Humanities & Social Sciences) — Best College Courses:**\n\n"
            "1. **BS Psychology (BS Psych):** Clinical/HR/counseling track; PRC Psychometrician Board Exam (₱18k–₱50k/mo).\n"
            "2. **Bachelor of Secondary Education (BSEd):** Teaching & curriculum design; LET Board Exam (₱18k–₱45k/mo).\n"
            "3. **BA Political Science / BA Communication / BS Social Work:** Pre-law, public policy, media, and community development (₱18k–₱55k/mo).\n"
            "4. **BS Hospitality / BS Tourism Management (BSHM / BSTM):** Great fit if you love people, events, airlines, and global service!\n\n"
            "*Alin sa Psychology/Pre-Law, Teaching, Media, o Tourism & Hospitality ang mas gusto mo?*"
        ),
        "stem": (
            "**STEM (Science, Technology, Engineering & Math) — Best College Courses:**\n\n"
            "1. **Engineering (BSCE, BSME, BSEE):** Infrastructure, machines, and power systems; PRC Board Exam (₱22k–₱65k/mo).\n"
            "2. **Allied Health (BS Nursing, BS MedTech, BS Pharmacy):** Hospital care, diagnostics, and clinical science; PRC Board Exam (₱20k–₱60k/mo locally; ₱120k+ abroad).\n"
            "3. **Computing & Data (BSCS, BSIT, BS Data Science):** Software engineering, AI, and analytics (₱25k–₱90k/mo).\n\n"
            "*Alin sa Engineering, Healthcare, o Computing ang mas malapit sa hilig mo?*"
        ),
        "abm": (
            "**ABM (Accountancy, Business & Management) — Best College Courses:**\n\n"
            "1. **BS Accountancy (BSA) & BS Management Accounting (BSMA):** Auditing, taxation, and corporate finance; CPA Board Exam (₱22k–₱75k/mo).\n"
            "2. **BS Business Administration (BSBA) & BS Entrepreneurship:** Marketing, operations, and startup leadership (₱20k–₱65k/mo).\n"
            "3. **BS Hospitality Management (BSHM) & BS Tourism Management (BSTM):** Hotel, airline, cruise, and resort operations (₱18k–₱55k/mo).\n\n"
            "*Mas gusto mo ba ang accounting/finance, pagnenegosyo, o hotel & tourism?*"
        ),
        "tvl": (
            "**TVL Track (ICT / Home Economics / Industrial Arts) — Best College Courses:**\n\n"
            "- **TVL-ICT:** **BSIT**, **BS Computer Science**, **BS Cybersecurity**, **BS Information Systems**, and **BSEMC** (₱22k–₱90k/mo).\n"
            "- **TVL-Home Economics (HE):** **BS Hospitality Management (BSHM)** and **BS Tourism Management (BSTM)** for hotel, culinary, airline, and cruise careers (₱18k–₱55k/mo).\n"
            "- **TVL-Industrial Arts (IA):** **BS Mechanical/Electrical/Civil Engineering** and **BS Industrial Design**.\n\n"
            "*Anong TVL track ang kinukuha mo o anong gawain ang pinakahilig mo?*"
        ),
        "ict": (
            "**TVL-ICT — Top College Courses:**\n\n"
            "1. **BS Information Technology (BSIT):** Web/mobile apps, cloud systems, and networking (₱22k–₱65k/mo).\n"
            "2. **BS Computer Science (BSCS):** Algorithms, software architecture, and AI (₱28k–₱90k/mo).\n"
            "3. **BS Cybersecurity / BSEMC:** Ethical hacking, network defense, and game development (₱25k–₱95k/mo).\n\n"
            "*Mahilig ka ba sa coding, cybersecurity, o game design?*"
        ),
        "arts": (
            "**Arts & Design Track — Top College Courses:**\n\n"
            "1. **BS Multimedia Arts (BSMMA):** Graphic design, UI/UX, motion graphics, and film (₱20k–₱60k/mo).\n"
            "2. **BS Architecture:** Architectural design & urban planning; 5 years + PRC Board Exam (₱20k–₱55k/mo).\n"
            "3. **BS Interior Design / BS Industrial Design / BSEMC:** Spatial interiors, product design, and 3D game art.\n\n"
            "*Mas hilig mo ba ang digital art/video o pag-design ng mga gusali at bahay?*"
        ),
        "gas": (
            "**GAS (General Academic Strand) — Top College Courses:**\n\n"
            "GAS gives you cross-disciplinary flexibility across almost all college programs: **Education (BSEd)**, **Psychology**, **Business Administration (BSBA)**, **Communication**, **Hospitality/Tourism (BSHM/BSTM)**, and **IT (BSIT)**.\n\n"
            "*Sabihin mo lang kung ano ang pinakahilig mong gawin sa free time mo!*"
        ),
    }
    for s_key, s_reply in strand_guides.items():
        if s_key in tokens or (s_key == "arts" and "arts & design" in q) or (s_key == "humss" and "humanities" in q):
            return {"text": s_reply}

    # 6. Course Comparison or Direct Course Lookup
    matched_frames = []
    for frame in KB.get_leaf_frames():
        short = frame.get_slot("short_code")[0].lower()
        fname = frame.name.lower()
        name_words = [w for w in fname.split() if len(w) > 4 and w not in ("science", "engineering", "management", "design", "business", "computer", "information", "technology")]
        if short in tokens or any(w in q for w in name_words):
            matched_frames.append(frame)

    if len(matched_frames) >= 2:
        f1, f2 = matched_frames[0], matched_frames[1]
        s1, _ = f1.get_slot("short_code")
        s2, _ = f2.get_slot("short_code")
        return {"text": (
            f"**Comparison: {f1.name} ({s1}) vs. {f2.name} ({s2})**\n\n"
            f"- **{s1} Focus:** {f1.get_slot('tagline')[0]}\n"
            f"  - *Salary:* {f1.get_slot('salary_bracket_php')[0]} | *Board Exam:* {f1.get_slot('licensure_board')[0]}\n"
            f"  - *Best Strands:* {', '.join(f1.get_slot('recommended_strands')[0])}\n"
            f"- **{s2} Focus:** {f2.get_slot('tagline')[0]}\n"
            f"  - *Salary:* {f2.get_slot('salary_bracket_php')[0]} | *Board Exam:* {f2.get_slot('licensure_board')[0]}\n"
            f"  - *Best Strands:* {', '.join(f2.get_slot('recommended_strands')[0])}\n\n"
            f"*Alin sa dalawang ito ang mas malapit sa gusto mong trabaho balang araw?*"
        )}

    if len(matched_frames) == 1:
        frame = matched_frames[0]
        short, _ = frame.get_slot("short_code")
        blurb, _ = frame.get_slot("blurb")
        salary, _ = frame.get_slot("salary_bracket_php")
        lic, _ = frame.get_slot("licensure_board")
        dur, _ = frame.get_slot("degree_duration")
        careers, _ = frame.get_slot("career_roles")
        strands, _ = frame.get_slot("recommended_strands")
        chain_str = " -> ".join(frame.get_inheritance_chain())
        return {"text": (
            f"**{frame.name} ({short})**\n\n"
            f"{blurb}\n\n"
            f"- **Frame Hierarchy:** `{chain_str}`\n"
            f"- **Recommended SHS Strands:** {', '.join(strands)}\n"
            f"- **Duration & Board Exam:** {dur} · {lic}\n"
            f"- **Estimated Starting Salary (PH):** {salary}\n"
            f"- **Career Paths:** {', '.join(careers[:4])}\n\n"
            f"*Gusto mo bang ikumpara ang {short} sa ibang course?*"
        )}

    # 7. NATURAL LANGUAGE INTEREST & HOBBY MATCHER
    interest_rules = [
        (["luto", "magluto", "pagluluto", "cook", "cooking", "bake", "baking", "food", "kusina", "culinary", "chef", "hotel", "resort", "events", "event", "cruise", "barko", "hospitality"],
         ["bshm", "bstm", "bsentrep"],
         "Pagluluto, Culinary, Hotel & Events Management"),
        (["travel", "biyahe", "byahe", "eroplano", "airline", "flight", "stewardess", "tourism", "tour", "pasyal", "airport", "ibang bansa"],
         ["bstm", "bshm", "bais"],
         "Travel, Airlines, Cruise & Global Tourism"),
        (["alaga", "mag-alaga", "hospital", "ospital", "pasyente", "patient", "gamot", "medicine", "medisina", "nurse", "doctor", "doktor", "dugo", "blood", "lab", "laboratory", "health", "kalusugan"],
         ["bsn", "bsmedtech", "bspharma"],
         "Healthcare, Medicine & Patient Care"),
        (["makinig", "payo", "magpayo", "tao", "ugali", "behavior", "mental", "isip", "psych", "counsel", "counseling", "hr", "human resource"],
         ["bspsy", "bssw", "bsed"],
         "Human Behavior, Counseling & Psychology"),
        (["turo", "magturo", "pagtuturo", "teach", "teaching", "teacher", "guro", "bata", "kids", "estudyante", "tutor", "explain"],
         ["bsed", "bspsy", "bacomm"],
         "Teaching, Mentoring & Education"),
        (["batas", "law", "abogado", "lawyer", "pulis", "police", "crim", "crime", "imbestiga", "investigate", "justice", "gobyerno", "government", "politics", "debate"],
         ["bapolsci", "bscrim", "bais"],
         "Law, Governance, Investigation & Public Service"),
        (["sulat", "magsulat", "pagsusulat", "write", "writing", "story", "stories", "balita", "news", "journalism", "vlogging", "vlog", "content", "social media", "salita", "public speaking", "host", "radio", "tv", "film", "pelikula"],
         ["bacomm", "bsmma", "bsed"],
         "Writing, Media, Broadcasting & Communication"),
        (["drawing", "magdrawing", "mag-drawing", "guhit", "art", "sining", "paint", "design", "edit", "video", "photo", "photography", "poster", "canva", "photoshop", "animation", "animat", "graphic", "ui", "ux"],
         ["bsmma", "bsemc", "bfaind"],
         "Visual Arts, Graphic Design, Video Editing & Animation"),
        (["bahay", "building", "gusali", "interior", "kwarto", "furniture", "sketch", "floor plan", "blueprint", "arkitekto", "architect"],
         ["bsarch", "bsid", "bsce"],
         "Architecture, Building Design & Interiors"),
        (["code", "coding", "program", "programming", "computer", "kompyuter", "pc", "laptop", "website", "web", "app", "software", "tech", "ai", "artificial intelligence"],
         ["bsit", "bscs", "bsis"],
         "Programming, Apps, Websites & Software"),
        (["game", "games", "gaming", "laro", "maglaro", "esports", "3d", "unity", "roblox", "minecraft"],
         ["bsemc", "bscs", "bsmma"],
         "Game Development & Interactive Media"),
        (["hack", "hacking", "security", "cyber", "network", "wifi", "server", "protect"],
         ["bscyber", "bsit", "bscs"],
         "Cybersecurity & Network Defense"),
        (["data", "stats", "statistics", "graph", "excel", "research", "analyze", "analysis", "numbers", "numero", "math", "puzzle", "logic"],
         ["bsds", "bscs", "bsa"],
         "Data Science, Analytics & Mathematics"),
        (["benta", "magbenta", "negosyo", "business", "perahan", "pera", "money", "invest", "startup", "online shop", "shopee", "tiktok shop", "manage", "leader", "lead"],
         ["bsba", "bsentrep", "bsa"],
         "Business, Entrepreneurship & Leadership"),
        (["compute", "magcompute", "accounting", "audit", "budget", "tax", "libro", "records", "finance", "bangko", "bank", "cpa"],
         ["bsa", "bsma", "bsba"],
         "Accounting, Auditing & Corporate Finance"),
        (["tayo", "magtayo", "tulay", "kalsada", "construction", "semento", "engineer", "inhinyero", "structure"],
         ["bsce", "bsarch", "bsme"],
         "Civil Engineering & Infrastructure"),
        (["makina", "kotse", "motor", "sasakyan", "robot", "robotics", "assemble", "kumpuni", "magkumpuni", "fix", "repair", "gadget", "appliances", "tools", "welding"],
         ["bsme", "bsee", "bfaind"],
         "Machines, Robotics, Mechanics & Hands-On Building"),
        (["kuryente", "electrical", "circuit", "wiring", "electronics", "solar", "power", "battery", "arduino"],
         ["bsee", "bsme", "bsit"],
         "Electrical Systems, Power & Electronics"),
        (["barko", "port", "shipping", "cargo", "logistics", "customs", "import", "export"],
         ["bsca", "bsba", "bshm"],
         "Customs Administration, Logistics & Global Trade"),
    ]

    matched_courses = []
    matched_themes = []
    for keywords, c_ids, theme_label in interest_rules:
        if any(kw in q for kw in keywords):
            matched_themes.append(theme_label)
            for cid in c_ids:
                if cid not in matched_courses:
                    matched_courses.append(cid)

    if matched_courses:
        course_cards_md = ""
        for rank_i, cid in enumerate(matched_courses[:3], 1):
            cframe = KB.frames.get(cid)
            if not cframe:
                continue
            cshort, _ = cframe.get_slot("short_code")
            ctag, _ = cframe.get_slot("tagline")
            csal, _ = cframe.get_slot("salary_bracket_php")
            clic, _ = cframe.get_slot("licensure_board")
            cstrands, _ = cframe.get_slot("recommended_strands")
            course_cards_md += (
                f"**{rank_i}. {cframe.name} ({cshort})**\n"
                f"- *Bakit bagay sa'yo:* {ctag}\n"
                f"- *Best Strands:* {', '.join(cstrands)} | *Board Exam:* {clic}\n"
                f"- *Starting Salary (PH):* {csal}\n\n"
            )
        theme_summary = " & ".join(matched_themes[:2])
        return {"text": (
            f"Base sa sinabi mo (**\"{raw_msg}\"**), nagma-match ang hilig mo sa **{theme_summary}**! Heto ang **Top {min(3, len(matched_courses))} College Courses** na pinakabagay sa'yo:\n\n"
            f"{course_cards_md}"
            f"*Gusto mo bang i-compare ang alinman sa mga courses na ito o tanungin kung anong subjects ang pag-aaralan dito?*"
        )}

    # 8. Salary, "Gusto ko agad yumaman", & "Alin ang in-demand?" Queries
    if any(w in q for w in ["yumaman", "mayaman", "rich", "milyon", "million", "pera agad", "fastest money", "madaling yumaman"]):
        return {"text": (
            "**Mga College Courses na Pinakamabilis Magpa-Yaman (High-Earning & Scalable Paths):**\n\n"
            "1. **Tech & AI Engineering (BS Computer Science, BSIT, BS Data Science, BS Cybersecurity):**\n"
            "   - *Bakit mabilis ang pera:* Pwede kang mag-freelance o mag-remote work sa US/European companies habang nasa Pilipinas ka (**₱80,000 – ₱200,000+/month** kahit wala pang 3–5 years experience) o magtayo ng sariling tech/SaaS startup.\n"
            "2. **Business, Finance & Entrepreneurship (BS Entrepreneurship, BS Accountancy, BSBA):**\n"
            "   - *Bakit mabilis ang pera:* Walang kisame (no salary cap) ang negosyo, e-commerce, investments, at corporate finance.\n"
            "3. **Healthcare & Cruise/Aviation Abroad (BS Nursing, BSHM, BSTM):**\n"
            "   - *Bakit mabilis ang pera:* Kapag nag-abroad sa US, UK, Canada, o international cruise lines, umaabot agad sa **₱120,000 – ₱250,000+/month** ang kita.\n\n"
            "*Alin sa Tech/Remote Work, Pagnenegosyo, o Pag-aabroad ang mas trip mong diskarte?*"
        )}

    if any(w in q for w in ["in demand", "in-demand", "indemand", "uso", "maraming trabaho", "madaling makahanap", "hire", "hiring", "future proof", "future-proof"]):
        return {"text": (
            "**Pinaka-In-Demand na College Courses Ngayon (2026 & Beyond):**\n\n"
            "1. **Computing, AI & Cybersecurity (BSCS, BSIT, BS Data Science, BS Cybersecurity):**\n"
            "   - Top 1 sa global hiring dahil lahat ng kumpanya ngayon ay lumilipat sa AI, cloud, at data security (**₱28,000 – ₱95,000/month**).\n"
            "2. **Healthcare Professionals (BS Nursing, BS MedTech, BS Pharmacy):**\n"
            "   - Matinding shortage sa buong mundo (US, UK, Germany, Canada, Australia) kaya halos guaranteed ang trabaho locally at abroad.\n"
            "3. **Accountancy, Logistics & Hospitality/Tourism (BSA, BS Customs Admin, BSHM, BSTM):**\n"
            "   - Tuloy-tuloy ang demand sa BPO finance, global supply chain, at international hotels/airlines.\n"
            "4. **Civil, Electrical & Mechanical Engineering (BSCE, BSEE, BSME):**\n"
            "   - Mataas ang demand sa renewable energy, infrastructure, at manufacturing projects.\n\n"
            "*Anong SHS strand mo para mapili natin ang pinaka-in-demand na course na bagay sa'yo?*"
        )}

    if any(w in q for w in ["salary", "sahod", "sweldo", "pay", "kita", "income", "mataas", "malaki"]):
        return {"text": (
            "**Highest-Paying Philippine College Courses in AURA:**\n\n"
            "- **Tech & Data (BSCS, BS Data Science, BS Cybersecurity):** ₱28,000 – ₱95,000/month.\n"
            "- **Engineering & Accountancy (BSCE, BSEE, BSME, BSA):** ₱22,000 – ₱75,000/month once PRC-licensed.\n"
            "- **Healthcare & Aviation/Cruise (BS Nursing, BSHM, BSTM):** ₱18,000 – ₱55,000/month locally, and **₱120,000+/month** internationally.\n\n"
            "*Anong specific course o salary range (hal. \"iyong 100,000\" o \"BSIT salary\") ang gusto mong malaman?*"
        )}

    if any(w in q for w in ["board", "prc", "license", "licensure", "non-board", "walang board"]):
        return {"text": (
            "**PRC Board Exam vs. Non-Board Courses:**\n\n"
            "- **With PRC Board Exam:** BS Civil/Mechanical/Electrical Engineering, BS Architecture, BS Accountancy (CPA), BS Nursing, BS MedTech, BS Pharmacy, BS Psychology, BSEd (LET), BS Criminology, BS Social Work.\n"
            "- **Non-Board (Portfolio & Industry-Driven):** BSIT, BS Computer Science, BS Data Science, BSBA, BS Hospitality Management (BSHM), BS Tourism Management (BSTM), BS Multimedia Arts, BA Communication.\n\n"
            "*Mas gusto mo ba ng may PRC Board Exam o Non-Board course?*"
        )}

    # 9. Smart Fuzzy Search across all 30 Course Names, Careers, Subjects & Descriptions
    best_fuzzy = []
    q_words = [w for w in tokens if len(w) >= 3 and w not in ("what", "which", "about", "course", "courses", "ano", "anong", "tungkol", "paano", "gusto", "mahilig", "ako", "mag", "yung", "iyong", "ang", "mga", "saan", "bakit")]
    if q_words:
        for frame in KB.get_leaf_frames():
            haystack = " ".join([
                frame.name.lower(),
                frame.get_slot("tagline")[0].lower(),
                frame.get_slot("blurb")[0].lower(),
                " ".join(frame.get_slot("career_roles")[0]).lower(),
                " ".join(frame.get_slot("core_subjects")[0]).lower(),
            ])
            hits = sum(1 for w in q_words if w in haystack)
            if hits > 0:
                best_fuzzy.append((hits, frame))
        best_fuzzy.sort(key=lambda x: x[0], reverse=True)

    if best_fuzzy:
        top_hits = [f for _, f in best_fuzzy[:3]]
        lines_md = ""
        for idx_f, cf in enumerate(top_hits, 1):
            sc, _ = cf.get_slot("short_code")
            tg, _ = cf.get_slot("tagline")
            sl, _ = cf.get_slot("salary_bracket_php")
            lines_md += f"**{idx_f}. {cf.name} ({sc})** — {tg} *(Starting Pay: {sl})*\n"
        return {"text": (
            f"Heto ang mga college courses sa AURA na pinakamalapit sa tanong mong **\"{raw_msg}\"**:\n\n"
            f"{lines_md}\n"
            f"*I-type lang ang course code (hal. `{top_hits[0].get_slot('short_code')[0]}`) kung gusto mo ng buong details at subjects nito!*"
        )}

    # 10. Dynamic Context-Aware Guidance
    current_answers = st.session_state.get("answers", {})
    live_note = ""
    if current_answers:
        answered_qs = [CONSULTATION_QUESTIONS[i] for i in range(len(CONSULTATION_QUESTIONS)) if CONSULTATION_QUESTIONS[i]["id"] in current_answers]
        live_sf = ENGINE.build_student_frame(current_answers, answered_qs)
        live_res = ENGINE.infer(live_sf)
        top_r = live_res[0]
        top_f = top_r["frame"]
        top_short, _ = top_f.get_slot("short_code")
        live_note = f"\n\n*(Live Working Memory: Ang #1 match mo ngayon ay **{top_f.name} ({top_short})** at **{top_r['match']:.1f}%**.)*"

    return {"text": (
        f"Interesante ang tanong mo tungkol sa **\"{raw_msg}\"**! Para maibigay ko ang pinaka-eksaktong sagot, sabihin mo lang kung aling angle ang gusto mong i-explore:\n\n"
        "- **Career & Salary Path:** Hal. *\"Paano umaabot sa ₱100,000 ang sahod?\"* o *\"Anong course ang may mataas na sahod abroad?\"*\n"
        "- **Course & Strand Match:** Hal. *\"Best courses for HUMSS / STEM / ABM\"* o *\"Mahilig ako magluto / mag-code / mag-drawing\"*\n"
        "- **Live Result Reasoning:** Hal. *\"Bakit ito ang lumabas sa result ko?\"*\n"
        "- **Scholarships & Study Advice:** Hal. *\"Paano mag-apply sa DOST o CHED?\"*"
        f"{live_note}"
    )}


# =============================================================================
# 2. CLEAN, SPACIOUS, WELL-ORGANIZED STYLING
# =============================================================================

def get_ui_css() -> str:
    return """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Sora:wght@500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap');
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:opsz,wght,FILL,GRAD@24,500,1,0');
:root {
  --bg: #080B12; --surface: rgba(255,255,255,0.045); --surface-2: rgba(255,255,255,0.075);
  --line: rgba(255,255,255,0.10); --line-2: rgba(255,255,255,0.18);
  --tx: #EAF0FB; --tx2: #B4BFD3; --tx3: #8793AB;
  --brand: #FF6B00; --brand-2: #FF8A3D; --blue: #6EA8FF; --cyan: #5EE1F0; --green: #5EE0A0;
}
.material-symbols-outlined {
  font-family: 'Material Symbols Outlined' !important; font-weight: normal; font-style: normal; font-size: 20px; line-height: 1;
  display: inline-flex; align-items: center; justify-content: center; white-space: nowrap; -webkit-font-smoothing: antialiased;
}
@keyframes auraMeterFlow { 0% { background-position: 0% 50%; } 100% { background-position: 200% 50%; } }
@keyframes auraStandbyScan { 0% { left: -35%; width: 35%; } 50% { left: 35%; width: 45%; } 100% { left: 100%; width: 35%; } }
@keyframes auraBlobMorph {
  0%, 100% { border-radius: 58% 42% 55% 45% / 48% 56% 44% 52%; }
  25% { border-radius: 42% 58% 40% 60% / 58% 42% 58% 42%; }
  50% { border-radius: 50% 50% 38% 62% / 40% 60% 40% 60%; }
  75% { border-radius: 36% 64% 52% 48% / 52% 38% 62% 48%; }
}
@keyframes auraBlobBounce {
  0%, 100% { transform: translateY(0) scale(1, 1) rotate(-3deg); }
  18% { transform: translateY(2px) scale(1.12, 0.88) rotate(0deg); }
  42% { transform: translateY(-7px) scale(0.92, 1.1) rotate(4deg); }
  60% { transform: translateY(0) scale(1.08, 0.92) rotate(0deg); }
  78% { transform: translateY(-2px) scale(0.98, 1.03) rotate(-2deg); }
}
@keyframes auraNodePulse { 0%, 100% { transform: scale(0.75); opacity: 0.65; } 50% { transform: scale(1.25); opacity: 1; } }
@keyframes auraOrbit { to { transform: rotate(360deg); } }
@keyframes auraLetterBob { 0%, 100% { transform: translateY(0) rotate(var(--r, 0deg)); } 50% { transform: translateY(-4px) rotate(calc(var(--r, 0deg) * -1)); } }
@keyframes auraLetterJump {
  0% { transform: translateY(0) scale(1, 1); } 30% { transform: translateY(2px) scale(1.15, 0.85); }
  60% { transform: translateY(-12px) scale(0.9, 1.15) rotate(var(--r, 0deg)); } 100% { transform: translateY(0) scale(1, 1); }
}
@keyframes auraBlink { 50% { opacity: 0; } }
@keyframes auraStatusPing { 0% { box-shadow: 0 0 0 0 rgba(16,185,129,0.6); } 100% { box-shadow: 0 0 0 7px rgba(16,185,129,0); } }
@keyframes auraRise { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

html, body { background: var(--bg) !important; }
.stApp, [data-testid="stAppViewContainer"], .stMain, [data-testid="stMain"] { background: transparent !important; }
.stApp {
  background-image:
    radial-gradient(900px 520px at 8% -6%, rgba(80,120,255,0.16), transparent 62%),
    radial-gradient(760px 480px at 100% 4%, rgba(255,107,0,0.10), transparent 60%),
    linear-gradient(rgba(255,255,255,0.028) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.028) 1px, transparent 1px) !important;
  background-size: 100% 100%, 100% 100%, 44px 44px, 44px 44px !important;
  font-family: 'Plus Jakarta Sans', system-ui, sans-serif; color: var(--tx) !important; font-size: 15.5px !important;
}
[data-testid="stHeader"] { background: transparent !important; height: 0 !important; }
[data-testid="stToolbar"] { display: none !important; }
#MainMenu, footer { visibility: hidden; }
.block-container { position: relative; z-index: 1; max-width: 1180px; padding-top: 1.2rem !important; padding-bottom: 5.5rem !important; }
h1, h2, h3, h4 { font-family: 'Sora', sans-serif !important; color: var(--tx) !important; letter-spacing: -0.02em; }
p, li, span, label, div { color: var(--tx); }
[data-testid="stMarkdownContainer"] p, [data-testid="stCaptionContainer"] { color: var(--tx2) !important; }
strong { color: var(--tx); }
code { background: rgba(255,255,255,0.08) !important; color: var(--cyan) !important; border-radius: 6px; padding: 1px 6px; }
.icon-wrap { display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; }

/* ---------- AURA Nick-style living logo ---------- */
.aura-nick { display: flex; align-items: center; gap: 15px; cursor: pointer; user-select: none; }
.aura-blob {
  position: relative; width: 58px; height: 58px; flex-shrink: 0; display: flex; align-items: center; justify-content: center;
  background: #FF6B00; border: 2px solid rgba(255,255,255,0.9); box-shadow: 0 0 0 4px rgba(255,107,0,0.18), 0 8px 26px rgba(255,107,0,0.45);
  border-radius: 58% 42% 55% 45% / 48% 56% 44% 52%;
  animation: auraBlobMorph 5s ease-in-out infinite, auraBlobBounce 2.6s ease-in-out infinite;
}
.aura-nick:hover .aura-blob { animation-duration: 1.4s, 0.7s; background: #FF8A1F; }
.aura-nick:active .aura-blob { transform: scale(1.2, 0.8); }
.aura-blob svg { width: 38px; height: 38px; overflow: visible; }
.aura-blob .orbit { transform-box: fill-box; transform-origin: center; animation: auraOrbit 7s linear infinite; }
.aura-blob .node { transform-box: fill-box; transform-origin: center; animation: auraNodePulse 1.8s ease-in-out infinite; }
.aura-blob .node:nth-of-type(2) { animation-delay: 0.3s; } .aura-blob .node:nth-of-type(3) { animation-delay: 0.6s; }
.aura-blob .node:nth-of-type(4) { animation-delay: 0.9s; } .aura-blob .node:nth-of-type(5) { animation-delay: 1.2s; }
.aura-wordmark { display: flex; gap: 2px; line-height: 1; }
.aura-letter {
  display: inline-block; font-family: 'Sora', sans-serif; font-weight: 800; font-size: 30px; letter-spacing: -0.02em;
  color: #FFFFFF !important; text-shadow: 2px 2px 0 #FF6B00; animation: auraLetterBob 2.4s ease-in-out infinite;
}
.aura-letter:nth-child(1) { --r: -4deg; animation-delay: 0s; } .aura-letter:nth-child(2) { --r: 3deg; animation-delay: 0.15s; }
.aura-letter:nth-child(3) { --r: -3deg; animation-delay: 0.3s; } .aura-letter:nth-child(4) { --r: 4deg; animation-delay: 0.45s; }
.aura-nick:hover .aura-letter { animation: auraLetterJump 0.55s ease-out infinite; }
.aura-nick:hover .aura-letter:nth-child(2) { animation-delay: 0.08s; } .aura-nick:hover .aura-letter:nth-child(3) { animation-delay: 0.16s; } .aura-nick:hover .aura-letter:nth-child(4) { animation-delay: 0.24s; }
.aura-sys-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 8px; }
.aura-sys-chip {
  display: inline-flex; align-items: center; gap: 7px; padding: 4px 10px; border-radius: 7px;
  background: rgba(255,255,255,0.06); border: 1px solid var(--line); color: var(--tx2) !important;
  font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.06em;
}
.aura-sys-chip i { width: 7px; height: 7px; border-radius: 50%; background: #10B981; animation: auraStatusPing 1.6s ease-out infinite; }
.aura-sys-chip b { color: var(--brand-2) !important; animation: auraBlink 1s steps(2) infinite; font-weight: 700; }
.aura-sys-title { font-family: 'Sora', sans-serif; font-size: 11.5px; font-weight: 600; color: var(--tx3) !important; letter-spacing: 0.06em; }

.aura-brand-pill {
  display: inline-flex; align-items: center; gap: 8px; padding: 6px 14px; border-radius: 999px;
  background: rgba(255,107,0,0.10); border: 1px solid rgba(255,107,0,0.4);
  font-family: 'JetBrains Mono', monospace !important; font-weight: 700; font-size: 11px; letter-spacing: 0.08em; color: var(--brand-2) !important;
}
.aura-brand-pill span { color: var(--brand-2) !important; }
.aura-brand-pill .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--brand); animation: auraStatusPing 1.6s ease-out infinite; }
.aura-tag-pill {
  display: inline-flex; align-items: center; padding: 4px 11px; border-radius: 999px; background: rgba(110,168,255,0.12); border: 1px solid rgba(110,168,255,0.35);
  color: var(--blue) !important; font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.06em;
}

/* ---------- Surfaces ---------- */
.panel, .step-box, .course-card, .strength-card, .result-hero, .tcard {
  background: rgba(15,20,32,0.86) !important; border: 1px solid var(--line) !important; border-radius: 18px;
  -webkit-backdrop-filter: blur(10px); backdrop-filter: blur(10px);
  box-shadow: 0 10px 30px rgba(0,0,0,0.28);
}
[data-testid="stVerticalBlockBorderWrapper"] {
  background: rgba(15,20,32,0.86) !important; border: 1px solid var(--line) !important; border-radius: 16px !important;
  padding: 12px 14px !important; box-shadow: 0 8px 24px rgba(0,0,0,0.25) !important;
  transition: transform 0.16s ease, border-color 0.16s ease, background 0.16s ease !important;
}
[data-testid="stVerticalBlockBorderWrapper"]:hover { transform: translateY(-2px); background: var(--surface-2) !important; border-color: rgba(255,138,61,0.55) !important; }
.panel { padding: 20px 22px; margin-bottom: 16px; animation: auraRise 0.35s ease both; }
.step-box { padding: 16px 18px; transition: transform 0.18s ease, border-color 0.18s ease; }
.step-box:hover { transform: translateY(-3px); border-color: rgba(110,168,255,0.55) !important; }
.strength-card { padding: 12px 14px; margin-bottom: 0; border-radius: 14px; background: rgba(255,255,255,0.045) !important; }
.result-hero { padding: 22px 24px; border-top: 2px solid var(--brand) !important; margin-bottom: 18px; animation: auraRise 0.4s ease both; }
.tcard { padding: 16px 20px; margin-bottom: 10px; }

.hero-title { font-family: 'Sora', sans-serif; font-weight: 800; font-size: clamp(32px, 4.2vw, 50px); line-height: 1.1; letter-spacing: -0.03em; color: var(--tx) !important; margin: 14px 0 14px; }
.hero-title .grad { color: var(--brand-2) !important; -webkit-text-fill-color: var(--brand-2); }
.hero-sub { font-size: 16.5px; line-height: 1.65; color: var(--tx2) !important; margin: 0 0 18px; max-width: 520px; }
.hero-stats { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 20px; }
.hero-stat { padding: 8px 14px; border-radius: 12px; background: var(--surface); border: 1px solid var(--line); font-size: 13px; color: var(--tx2) !important; }
.hero-stat b { font-family: 'Sora', sans-serif; font-size: 17px; color: var(--tx) !important; margin-right: 5px; }
.grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 8px; }
@media (max-width: 860px) { .grid-3 { grid-template-columns: 1fr; } }
.step-num { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: var(--brand-2) !important; letter-spacing: 0.08em; }
.step-ttl { font-family: 'Sora', sans-serif; font-size: 16px; font-weight: 700; margin-top: 6px; color: var(--tx) !important; }
.step-txt { font-size: 13.5px; color: var(--tx3) !important; margin-top: 3px; line-height: 1.5; }

/* ---------- Course cards (compact) ---------- */
.course-card { overflow: hidden; margin-bottom: 14px; transition: transform 0.18s ease, border-color 0.18s ease; }
.course-card:hover { transform: translateY(-3px); border-color: rgba(255,138,61,0.55) !important; }
.course-banner { width: 100%; height: 104px; object-fit: cover; display: block; border-bottom: 1px solid var(--line); filter: saturate(0.9) brightness(0.92); }
.course-body { padding: 14px 16px 16px; }
.course-header { display: flex; align-items: center; gap: 10px; margin-bottom: 8px; }
.course-title { font-family: 'Sora', sans-serif; font-size: 14.5px; font-weight: 700; color: var(--tx) !important; margin: 0; line-height: 1.25; }
.course-cluster { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: var(--brand-2) !important; letter-spacing: 0.07em; margin-top: 3px; text-transform: uppercase; }
.course-desc { font-size: 13px; color: var(--tx3) !important; line-height: 1.55; margin: 6px 0 10px; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.course-meta-row { display: flex; flex-wrap: wrap; gap: 6px; }
.course-pill { font-size: 11.5px; font-weight: 600; padding: 4px 10px; border-radius: 999px; background: rgba(255,255,255,0.06); border: 1px solid var(--line); color: var(--tx2) !important; }
.course-pill.sal { background: rgba(94,224,160,0.10); border-color: rgba(94,224,160,0.35); color: var(--green) !important; }
.course-pill.lic { background: rgba(110,168,255,0.10); border-color: rgba(110,168,255,0.35); color: var(--blue) !important; }

/* ---------- Buttons ---------- */
.stButton>button, .stDownloadButton>button {
  font-family: 'Sora', sans-serif !important; font-weight: 600 !important; font-size: 13.5px !important; border-radius: 12px !important;
  border: 1px solid rgba(255,138,61,0.7) !important; background: var(--brand) !important; color: #FFFFFF !important;
  box-shadow: 0 6px 20px rgba(255,107,0,0.28) !important; padding: 0.5rem 1rem !important;
  transition: transform 0.12s ease, box-shadow 0.12s ease, background 0.12s ease !important;
}
.stButton>button:hover, .stDownloadButton>button:hover { transform: translateY(-2px); background: #FF8030 !important; box-shadow: 0 10px 26px rgba(255,107,0,0.4) !important; }
.stButton>button p, .stButton>button span, .stDownloadButton>button p { color: #FFFFFF !important; }
.stButton>button[kind="primary"] { background: var(--brand) !important; border: 1px solid rgba(255,138,61,0.7) !important; box-shadow: 0 6px 20px rgba(255,107,0,0.28) !important; }
.stButton>button[kind="secondary"] { background: rgba(255,255,255,0.05) !important; color: var(--tx) !important; border: 1px solid var(--line-2) !important; box-shadow: none !important; }
.stButton>button[kind="secondary"] p, .stButton>button[kind="secondary"] span { color: var(--tx) !important; }
.stButton>button[kind="secondary"]:hover { background: rgba(255,255,255,0.10) !important; border-color: var(--brand-2) !important; box-shadow: none !important; }

/* ---------- Tabs / inputs / expander ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 6px; background: rgba(255,255,255,0.04); border: 1px solid var(--line); padding: 5px; border-radius: 14px; margin-bottom: 16px; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none !important; }
.stTabs [data-baseweb="tab"] { border-radius: 10px; padding: 8px 14px; font-family: 'Sora', sans-serif; font-weight: 600; font-size: 13.5px; color: var(--tx3) !important; background: transparent; }
.stTabs [data-baseweb="tab"] p { color: inherit !important; }
.stTabs [aria-selected="true"] p { color: #FFB27A !important; }
.stTabs [aria-selected="true"] { background: rgba(255,107,0,0.16) !important; color: #FFB27A !important; box-shadow: inset 0 0 0 1px rgba(255,107,0,0.45); }
[data-testid="stExpander"] { background: var(--surface) !important; border: 1px solid var(--line) !important; border-radius: 14px !important; }
[data-testid="stExpander"] summary p { color: var(--tx2) !important; font-weight: 600; }
[data-baseweb="select"] > div, [data-baseweb="input"] > div { background: rgba(255,255,255,0.05) !important; border: 1px solid var(--line-2) !important; border-radius: 10px !important; }
[data-baseweb="select"] *, [data-baseweb="input"] input { color: var(--tx) !important; }
[data-testid="stSelectbox"] label p, [data-testid="stCheckbox"] label p, [data-testid="stToggle"] label p, [data-testid="stSlider"] label p { color: var(--tx2) !important; }

/* ---------- Bars, chips ---------- */
.strength-top { display: flex; justify-content: space-between; align-items: center; font-size: 13.5px; font-weight: 600; margin-bottom: 6px; color: var(--tx) !important; }
.result-hero .badge {
  display: inline-block; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.07em; text-transform: uppercase;
  padding: 6px 13px; border-radius: 999px; background: rgba(255,107,0,0.14); border: 1px solid rgba(255,107,0,0.5); color: #FFB27A !important; font-weight: 700;
}
.result-hero h2 { font-size: clamp(21px, 2.6vw, 28px); line-height: 1.2; margin: 0; color: var(--tx) !important; }
.result-hero .tagline { font-size: 14.5px; color: var(--tx2) !important; line-height: 1.6; margin: 12px 0 0; }
.chain-box { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 12px 14px; border-radius: 12px; background: rgba(255,255,255,0.04); border: 1px solid var(--line); margin: 10px 0; }
.node-pill { padding: 5px 12px; border-radius: 999px; font-family: 'JetBrains Mono', monospace; font-size: 12px; font-weight: 700; background: rgba(110,168,255,0.12); border: 1px solid rgba(110,168,255,0.35); color: var(--blue) !important; }
.node-pill.leaf { background: var(--brand); border-color: var(--brand); color: #FFFFFF !important; }
.chip { display: inline-block; padding: 5px 12px; border-radius: 999px; font-size: 12.5px; font-weight: 600; background: rgba(255,255,255,0.06); border: 1px solid var(--line); margin: 3px 5px 3px 0; color: var(--tx2) !important; }
.chip.inh { background: rgba(244,114,182,0.10); border-color: rgba(244,114,182,0.35); color: #F9A8D4 !important; }
.tcard h3 { margin: 0; font-size: 16px; color: var(--tx) !important; }
.tcard .meta { font-size: 12.5px; color: var(--tx3) !important; margin-top: 3px; }
.tcard p { font-size: 13.5px; color: var(--tx2) !important; line-height: 1.55; }
.meter, .strength-track { position: relative; height: 8px; border-radius: 999px; background: rgba(255,255,255,0.08); overflow: hidden; margin-top: 8px; }
.meter>span, .strength-fill {
  display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, #3B82F6, #5EE1F0, #3B82F6); background-size: 200% 100%;
  transition: width 0.65s cubic-bezier(0.22, 1, 0.36, 1); animation: auraMeterFlow 3s linear infinite;
}
.meter.rank-1>span { background: linear-gradient(90deg, #FF6B00, #FFB27A, #FF6B00); background-size: 200% 100%; }
.meter.rank-2>span, .meter.rank-3>span, .meter.rank-4>span { background: linear-gradient(90deg, #3B82F6, #5EE1F0, #3B82F6); background-size: 200% 100%; }
.meter.standby>span { position: absolute; top: 0; width: 35%; animation: auraStandbyScan 2.2s ease-in-out infinite; }
.section-title { font-family: 'Sora', sans-serif; font-size: 18px; font-weight: 700; margin: 22px 0 10px; color: var(--tx) !important; display: flex; align-items: center; gap: 10px; }
.small-muted { font-size: 13.5px; color: var(--tx3) !important; line-height: 1.55; }
.small-muted strong { color: var(--tx2) !important; }
.opt { border-radius: 12px; padding: 10px 12px; margin-bottom: 8px; background: rgba(255,255,255,0.035); border: 1px solid var(--line); min-height: 82px; }
.opt.sel { background: rgba(255,107,0,0.12); border-color: rgba(255,107,0,0.6); }
.opt-ic { width: 32px; height: 32px; border-radius: 9px; background: rgba(255,255,255,0.07); border: 1px solid var(--line); display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.opt-ttl { font-family: 'Sora', sans-serif; font-size: 14.5px; font-weight: 700; color: var(--tx) !important; line-height: 1.25; }
.opt-sub { font-size: 12.5px; color: var(--tx3) !important; line-height: 1.45; margin-top: 3px; }
.opt-tag { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: var(--tx3) !important; letter-spacing: 0.04em; }
.opt-pick { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; padding: 3px 9px; border-radius: 999px; background: var(--brand); color: #FFFFFF !important; letter-spacing: 0.05em; }

/* ---------- Floating advisor (glass) ---------- */
div[data-testid="stElementContainer"]:has([data-testid="stPopover"]), div[data-testid="stPopover"] {
  position: fixed !important; bottom: 24px !important; right: 26px !important; left: auto !important; top: auto !important; z-index: 99999 !important; width: auto !important;
}
div[data-testid="stPopover"] > button {
  width: auto !important; min-width: 150px !important; height: 46px !important; border-radius: 999px !important; padding: 0 20px !important;
  background: rgba(20,26,40,0.62) !important; -webkit-backdrop-filter: blur(14px) saturate(160%); backdrop-filter: blur(14px) saturate(160%);
  color: var(--tx) !important; border: 1px solid rgba(255,255,255,0.22) !important;
  font-family: 'JetBrains Mono', monospace !important; font-size: 12.5px !important; font-weight: 700 !important; letter-spacing: 0.06em;
  box-shadow: 0 10px 30px rgba(0,0,0,0.45), inset 0 1px 0 rgba(255,255,255,0.12) !important;
}
div[data-testid="stPopover"] > button:hover { background: rgba(30,38,58,0.8) !important; border-color: var(--brand-2) !important; transform: none; }
div[data-testid="stPopover"] > button p, div[data-testid="stPopover"] > button span { color: var(--tx) !important; font-family: 'JetBrains Mono', monospace !important; }
div[data-testid="stPopoverBody"], div[data-baseweb="popover"] > div {
  background: rgba(12,16,27,0.88) !important; -webkit-backdrop-filter: blur(24px) saturate(170%); backdrop-filter: blur(24px) saturate(170%);
  border: 1px solid rgba(255,255,255,0.16) !important; border-radius: 22px !important; box-shadow: 0 28px 70px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.12) !important;
}
div[data-testid="stPopoverBody"] * { font-family: 'Sora', system-ui, sans-serif; }
div[data-testid="stPopoverBody"] p, div[data-testid="stPopoverBody"] li { color: #EAF0FB !important; font-size: 14px !important; line-height: 1.65 !important; font-weight: 500 !important; }
div[data-testid="stPopoverBody"] [data-testid="stVerticalBlockBorderWrapper"] { background: rgba(255,255,255,0.06) !important; border: 1px solid rgba(255,255,255,0.12) !important; border-radius: 14px !important; box-shadow: none !important; transform: none !important; }
div[data-testid="stPopoverBody"] [data-testid="stVerticalBlockBorderWrapper"]:hover { background: rgba(255,255,255,0.09) !important; transform: none !important; border-color: rgba(255,255,255,0.2) !important; }
div[data-testid="stPopoverBody"] form { background: transparent !important; border: none !important; padding: 0 !important; }
div[data-testid="stPopoverBody"] input { background: rgba(255,255,255,0.08) !important; color: #EAF0FB !important; border: 1px solid rgba(255,255,255,0.16) !important; border-radius: 12px !important; font-size: 14px !important; font-weight: 500 !important; }
div[data-testid="stPopoverBody"] input::placeholder { color: #8793AB !important; opacity: 1; }
div[data-testid="stPopoverBody"] form button, div[data-testid="stPopoverBody"] form .stButton > button[kind], div[data-testid="stPopoverBody"] [data-testid="stFormSubmitButton"] button { background: var(--brand) !important; color: #FFFFFF !important; border: none !important; border-radius: 12px !important; font-family: 'JetBrains Mono', monospace !important; font-weight: 700 !important; letter-spacing: 0.05em; box-shadow: none !important; }
div[data-testid="stPopoverBody"] form button p { color: #FFFFFF !important; }
.aura-ai-head { display: flex; align-items: center; gap: 12px; padding: 4px 2px 12px; border-bottom: 1px solid rgba(255,255,255,0.12); margin-bottom: 8px; }
.aura-ai-core { position: relative; width: 40px; height: 40px; border-radius: 12px; flex-shrink: 0; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.16); display: flex; align-items: center; justify-content: center; }
.aura-ai-core::after { content: ""; position: absolute; inset: -4px; border-radius: 15px; border: 1px dashed rgba(110,168,255,0.6); animation: auraOrbit 9s linear infinite; }
.aura-ai-name { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 15px; color: #EAF0FB !important; }
.aura-ai-status { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; color: var(--blue) !important; letter-spacing: 0.05em; margin-top: 2px; display: flex; align-items: center; gap: 6px; }
.aura-ai-status i { width: 6px; height: 6px; border-radius: 50%; background: #10B981; animation: auraStatusPing 1.6s ease-out infinite; }
.chat-bubble-user { background: var(--brand); border-radius: 14px 14px 4px 14px; padding: 10px 14px; margin: 8px 0 8px 32px; font-family: 'Sora', sans-serif; font-size: 14px; color: #FFFFFF !important; text-align: right; font-weight: 600; }

.res-thumb { width: 190px; height: 118px; object-fit: cover; border-radius: 14px; border: 1px solid var(--line); filter: saturate(0.92) brightness(0.95); flex-shrink: 0; }
.res-meta { font-size: 13px; font-weight: 600; color: var(--blue) !important; margin-top: 4px; }
.persona-card { margin-top: 16px; padding: 13px 16px; border-radius: 14px; background: rgba(255,255,255,0.045); border: 1px solid var(--line); border-left: 3px solid var(--accent, #FF6B00); display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; }
.persona-lbl { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: 0.08em; color: var(--tx3) !important; text-transform: uppercase; }
.persona-ttl { font-family: 'Sora', sans-serif; font-size: 16px; font-weight: 700; color: var(--tx) !important; margin-top: 3px; }
.persona-txt { font-size: 13px; color: var(--tx2) !important; margin-top: 2px; }
.pay-box { text-align: right; padding: 8px 14px; border-radius: 12px; background: rgba(94,224,160,0.08); border: 1px solid rgba(94,224,160,0.3); }
.pay-lbl { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: var(--tx3) !important; letter-spacing: 0.08em; }
.pay-val { font-family: 'Sora', sans-serif; font-size: 15px; font-weight: 700; color: var(--green) !important; }
.course-foot { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: var(--tx3) !important; letter-spacing: 0.04em; margin-top: 10px; }
.stat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-top: 16px; }
.stat-lbl { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; color: var(--tx3) !important; letter-spacing: 0.08em; text-transform: uppercase; }
.stat-val { font-size: 14px; font-weight: 700; color: var(--tx) !important; margin-top: 4px; line-height: 1.35; }
.skill-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 10px; }
iframe[height="0"] { display: block; }
div[data-testid="stElementContainer"]:has(iframe[height="0"]) { position: absolute !important; height: 0 !important; overflow: hidden !important; margin: 0 !important; }
/* =====================================================================
   v25 POLISH OVERRIDES
   ===================================================================== */
#aura-bg { opacity: 0.45 !important; }

/* --- No more "jumping" targets: hover never moves a clickable thing --- */
.stButton>button:hover, .stDownloadButton>button:hover,
.stButton>button:active, .stDownloadButton>button:active { transform: none !important; }
[data-testid="stVerticalBlockBorderWrapper"]:hover { transform: none !important; }
.stButton>button:hover, .stDownloadButton>button:hover { filter: brightness(1.08); }

/* --- Persistent tab bar (radio styled as tabs: keeps its place on every rerun) --- */
[class*="st-key-tabnav_"] { margin: 2px 0 20px; }
[class*="st-key-tabnav_"] [data-testid="stRadio"] > label { display: none !important; }
[class*="st-key-tabnav_"] div[role="radiogroup"] {
  display: flex !important; flex-wrap: wrap; gap: 12px; padding: 8px;
  background: rgba(11,15,25,0.96); border: 1px solid var(--line); border-radius: 18px;
  -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
}
[class*="st-key-tabnav_"] label[data-baseweb="radio"] {
  flex: 1 1 0; min-width: 160px; margin: 0 !important; padding: 13px 18px !important;
  display: flex; align-items: center; justify-content: center; text-align: center;
  border-radius: 12px; border: 1px solid rgba(255,255,255,0.06); background: rgba(255,255,255,0.045);
  cursor: pointer; transition: background .15s ease, border-color .15s ease, box-shadow .15s ease;
}
[class*="st-key-tabnav_"] label[data-baseweb="radio"] > div:not(:has([data-testid="stMarkdownContainer"])) { display: none !important; }
[class*="st-key-tabnav_"] label[data-baseweb="radio"] [data-testid="stMarkdownContainer"] { width: 100%; }
[class*="st-key-tabnav_"] label[data-baseweb="radio"] p {
  margin: 0 !important; font-family: 'Sora', sans-serif; font-size: 14.5px !important; font-weight: 700 !important;
  letter-spacing: 0.03em; line-height: 1.3; color: #D5DDEC !important; text-align: center;
}
[class*="st-key-tabnav_"] label[data-baseweb="radio"]:hover { background: rgba(255,255,255,0.10); border-color: rgba(255,138,61,0.55); }
[class*="st-key-tabnav_"] label[data-baseweb="radio"]:has(input:checked) {
  background: rgba(255,107,0,0.20); border-color: rgba(255,107,0,0.85);
  box-shadow: inset 0 0 0 1px rgba(255,107,0,0.28), 0 8px 22px rgba(255,107,0,0.18);
}
[class*="st-key-tabnav_"] label[data-baseweb="radio"]:has(input:checked) p { color: #FFC79B !important; }
@media (max-width: 640px) { [class*="st-key-tabnav_"] label[data-baseweb="radio"] { flex: 1 1 calc(50% - 12px); min-width: 0; padding: 12px 10px !important; } }

/* --- Step cards: CAPS titles, equal spacing, equal heights --- */
.grid-3 { gap: 16px; align-items: stretch; }
.step-box { display: flex; flex-direction: column; gap: 8px; padding: 20px 22px; height: 100%; box-sizing: border-box; }
.step-box:hover { transform: none; }
.step-num { letter-spacing: 0.16em; margin: 0; }
.step-ttl { text-transform: uppercase; letter-spacing: 0.1em; font-size: 14.5px; line-height: 1.4; margin: 0; }
.step-txt { font-size: 14px; color: var(--tx2) !important; margin: 0; line-height: 1.55; }
.section-title { text-transform: uppercase; letter-spacing: 0.1em; font-size: 15px; }

/* --- AURA AI Assistant header: visible, living logo --- */
.aura-ai-head { gap: 14px; }
.aura-ai-core { position: relative; width: 48px; height: 48px; flex-shrink: 0; background: transparent !important; border: none !important; display: flex; align-items: center; justify-content: center; }
.aura-ai-core::after { inset: -3px; border-radius: 50%; border: 1px dashed rgba(255,138,61,0.65); animation: auraOrbit 9s linear infinite; }
.aura-blob.sm { width: 42px; height: 42px; border-width: 2px; box-shadow: 0 0 0 3px rgba(255,107,0,0.18), 0 6px 18px rgba(255,107,0,0.45); }
.aura-blob.sm svg { width: 27px; height: 27px; }
.aura-ai-name { text-transform: uppercase; letter-spacing: 0.1em; font-size: 14px; }

/* --- Course illustrations --- */
svg.course-banner { width: 100%; height: 124px; display: block; border-bottom: 1px solid var(--line); object-fit: initial; filter: none; }
svg.res-thumb { width: 236px; height: 132px; display: block; object-fit: initial; filter: none; border-radius: 16px; border: 1px solid var(--line-2); box-shadow: 0 10px 28px rgba(0,0,0,0.4); }

/* --- "Bakit #1" story card --- */
.why-card { background: rgba(15,20,32,0.9); border: 1px solid var(--line); border-radius: 20px; overflow: hidden; margin-bottom: 18px; box-shadow: 0 14px 36px rgba(0,0,0,0.32); animation: auraRise .4s ease both; }
.why-scene { position: relative; height: 176px; overflow: hidden; border-bottom: 1px solid var(--line); }
.why-scene svg { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.why-scene::after { content: ""; position: absolute; inset: 0; background: linear-gradient(90deg, rgba(8,11,18,0.92) 0%, rgba(8,11,18,0.55) 48%, rgba(8,11,18,0) 78%); }
.why-cap { position: absolute; z-index: 2; left: 26px; top: 0; bottom: 0; display: flex; flex-direction: column; justify-content: center; gap: 8px; max-width: 62%; }
.why-eyebrow { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.16em; color: var(--brand-2) !important; text-transform: uppercase; }
.why-title { font-family: 'Sora', sans-serif; font-size: clamp(21px, 2.8vw, 30px); font-weight: 800; line-height: 1.15; letter-spacing: -0.02em; color: #FFFFFF !important; margin: 0; }
.why-title em { font-style: normal; color: var(--brand-2) !important; }
.why-ring { position: absolute; z-index: 2; right: 22px; top: 22px; width: 82px; height: 82px; border-radius: 50%; display: flex; flex-direction: column; align-items: center; justify-content: center;
  background: conic-gradient(var(--brand) calc(var(--p) * 1%), rgba(255,255,255,0.14) 0); }
.why-ring::before { content: ""; position: absolute; inset: 7px; border-radius: 50%; background: #0E1422; }
.why-ring b, .why-ring span { position: relative; z-index: 1; }
.why-ring b { font-family: 'Sora', sans-serif; font-size: 19px; font-weight: 800; color: #FFFFFF !important; line-height: 1; }
.why-ring span { font-family: 'JetBrains Mono', monospace; font-size: 8.5px; font-weight: 700; letter-spacing: 0.14em; color: var(--tx3) !important; margin-top: 4px; }
.why-body { padding: 24px 26px 26px; }
.why-hook { font-family: 'Sora', sans-serif; font-size: 17px; font-weight: 600; line-height: 1.5; color: #FFD2AE !important; margin: 0 0 10px; padding-left: 14px; border-left: 3px solid var(--brand); }
.why-blurb { font-size: 14.5px; line-height: 1.7; color: var(--tx2) !important; margin: 0 0 6px; }
.why-sec { display: flex; align-items: center; gap: 10px; font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.16em; color: var(--tx3) !important; text-transform: uppercase; margin: 26px 0 12px; }
.why-sec::after { content: ""; flex: 1; height: 1px; background: linear-gradient(90deg, var(--line-2), transparent); }
.why-reasons { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 12px; }
.why-reason { display: flex; gap: 14px; padding: 15px 16px; border-radius: 14px; background: rgba(255,255,255,0.045); border: 1px solid var(--line); }
.why-reason .ic { width: 40px; height: 40px; flex-shrink: 0; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: rgba(255,107,0,0.14); border: 1px solid rgba(255,107,0,0.4); }
.why-reason .ic .material-symbols-outlined { font-size: 22px; color: var(--brand-2) !important; }
.why-reason .rt { font-family: 'Sora', sans-serif; font-size: 13.5px; font-weight: 700; color: #FFFFFF !important; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; text-transform: uppercase; letter-spacing: 0.06em; }
.why-reason .rb { font-size: 13.5px; line-height: 1.55; color: var(--tx2) !important; margin-top: 4px; }
.why-bonus { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; padding: 2px 8px; border-radius: 999px; background: rgba(94,224,160,0.14); border: 1px solid rgba(94,224,160,0.4); color: var(--green) !important; letter-spacing: 0.04em; text-transform: none; }
.why-tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-top: 26px; }
.why-tile { padding: 16px; border-radius: 14px; background: rgba(255,255,255,0.045); border: 1px solid var(--line); }
.why-tile .th { display: flex; align-items: center; gap: 8px; font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.12em; color: var(--tx3) !important; text-transform: uppercase; }
.why-tile .th .material-symbols-outlined { font-size: 18px; color: var(--tc, var(--brand-2)) !important; }
.why-tile .tv { font-size: 14.5px; font-weight: 700; line-height: 1.4; color: var(--tx) !important; margin-top: 9px; }
.why-chips { display: flex; flex-wrap: wrap; gap: 10px; }
.why-chip { display: inline-flex; align-items: center; gap: 8px; padding: 8px 14px; border-radius: 999px; font-size: 13px; font-weight: 600; background: rgba(110,168,255,0.10); border: 1px solid rgba(110,168,255,0.32); color: #CFE0FF !important; }
.why-chip .material-symbols-outlined { font-size: 17px; color: var(--blue) !important; }
.why-subj { display: flex; align-items: center; gap: 10px; padding: 9px 14px 9px 9px; border-radius: 12px; font-size: 13px; font-weight: 600; background: rgba(255,255,255,0.05); border: 1px solid var(--line); color: var(--tx) !important; }
.why-subj i { font-style: normal; width: 26px; height: 26px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; background: rgba(255,107,0,0.16); color: var(--brand-2) !important; }
.why-demand { display: flex; gap: 14px; align-items: center; margin-top: 24px; padding: 14px 18px; border-radius: 14px; background: rgba(94,224,160,0.08); border: 1px solid rgba(94,224,160,0.32); }
.why-demand .material-symbols-outlined { font-size: 26px; color: var(--green) !important; }
.why-demand b { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; letter-spacing: 0.14em; color: var(--green) !important; text-transform: uppercase; display: block; margin-bottom: 3px; }
.why-demand span.t { font-size: 14px; line-height: 1.5; color: var(--tx) !important; }
@media (max-width: 700px) { .why-cap { max-width: 100%; } .why-ring { top: auto; bottom: 14px; right: 14px; width: 66px; height: 66px; } .why-ring b { font-size: 15px; } .why-ring::before { inset: 6px; } }

/* --- 8 skill cards --- */
.sk-wrap { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 14px; margin-top: 4px; }
.sk-card { position: relative; padding: 18px 18px 16px; border-radius: 16px; background: rgba(15,20,32,0.9); border: 1px solid var(--line); overflow: hidden; }
.sk-card::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: var(--sk); }
.sk-card.top { border-color: color-mix(in srgb, var(--sk) 55%, transparent); background: linear-gradient(135deg, color-mix(in srgb, var(--sk) 13%, #0F1420), rgba(15,20,32,0.92) 60%); }
.sk-head { display: flex; align-items: center; gap: 13px; }
.sk-ic { width: 46px; height: 46px; flex-shrink: 0; border-radius: 14px; display: flex; align-items: center; justify-content: center; background: color-mix(in srgb, var(--sk) 18%, transparent); border: 1px solid color-mix(in srgb, var(--sk) 55%, transparent); }
.sk-ic .material-symbols-outlined { font-size: 26px; color: var(--sk) !important; }
.sk-name { font-family: 'Sora', sans-serif; font-size: 14px; font-weight: 800; color: #FFFFFF !important; text-transform: uppercase; letter-spacing: 0.09em; line-height: 1.2; }
.sk-sub { font-size: 12px; color: var(--tx3) !important; margin-top: 3px; }
.sk-pct { margin-left: auto; text-align: right; }
.sk-pct b { font-family: 'Sora', sans-serif; font-size: 24px; font-weight: 800; color: var(--sk) !important; line-height: 1; }
.sk-pct small { display: block; font-family: 'JetBrains Mono', monospace; font-size: 9.5px; font-weight: 700; letter-spacing: 0.12em; color: var(--tx3) !important; margin-top: 4px; }
.sk-bar { position: relative; height: 9px; border-radius: 999px; background: rgba(255,255,255,0.08); margin: 15px 0 11px; overflow: hidden; }
.sk-bar > span { display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, color-mix(in srgb, var(--sk) 55%, #fff 0%), var(--sk)); box-shadow: 0 0 12px color-mix(in srgb, var(--sk) 60%, transparent); }
.sk-desc { font-size: 12.5px; line-height: 1.5; color: var(--tx2) !important; margin: 0; }
.sk-rank { position: absolute; top: 12px; right: 14px; font-family: 'JetBrains Mono', monospace; font-size: 9.5px; font-weight: 700; letter-spacing: 0.12em; padding: 3px 8px; border-radius: 999px; background: var(--sk); color: #0B1020 !important; }
.sk-card.top .sk-pct { margin-top: 18px; }

/* =====================================================================
   v26 — buttons-as-tabs, hero stats, headings, compare, panel, chatbot
   ===================================================================== */
@keyframes auraShine { 0%, 55% { left: -70%; } 100% { left: 140%; } }
@keyframes auraFloat { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
@keyframes auraSpin { to { transform: rotate(360deg); } }
@keyframes auraGlowPulse { 0%, 100% { box-shadow: 0 0 0 0 rgba(255,107,0,0.5); } 70% { box-shadow: 0 0 0 14px rgba(255,107,0,0); } }
@keyframes auraSweep { 0% { background-position: -200% 0; } 100% { background-position: 200% 0; } }
@keyframes auraDot { 0%, 80%, 100% { transform: translateY(0) scale(.7); opacity: .4; } 40% { transform: translateY(-5px) scale(1.15); opacity: 1; } }

/* ---- global button polish ---- */
.stButton>button[kind="primary"], [data-testid="stBaseButton-primary"] {
  background: linear-gradient(135deg, #FF6B00 0%, #FF9A3D 100%) !important; position: relative; overflow: hidden;
  min-height: 50px; font-size: 14.5px !important; letter-spacing: 0.05em; border: 1px solid rgba(255,190,130,0.8) !important;
}
.stButton>button[kind="primary"]::after, [data-testid="stBaseButton-primary"]::after {
  content: ""; position: absolute; top: 0; left: -70%; width: 40%; height: 100%; pointer-events: none;
  background: linear-gradient(100deg, transparent, rgba(255,255,255,0.5), transparent); transform: skewX(-20deg); animation: auraShine 3.8s ease-in-out infinite;
}
.stButton>button[kind="secondary"], [data-testid="stBaseButton-secondary"] {
  min-height: 50px; font-size: 14.5px !important; letter-spacing: 0.04em;
  background: linear-gradient(135deg, rgba(110,168,255,0.12), rgba(255,255,255,0.05)) !important; border: 1px solid rgba(110,168,255,0.45) !important;
}
.stButton>button[kind="secondary"]:hover, [data-testid="stBaseButton-secondary"]:hover { border-color: #5EE1F0 !important; box-shadow: 0 0 22px rgba(94,225,240,0.28) !important; }
.stButton>button span[data-testid="stIconMaterial"], .stButton>button [data-testid="stIconMaterial"] { font-size: 22px !important; }

/* ---- button tab bar ---- */
[class*="st-key-tabnav_"] [data-testid="stHorizontalBlock"] {
  gap: 12px !important; padding: 8px; background: rgba(11,15,25,0.96); border: 1px solid var(--line); border-radius: 18px; margin-bottom: 24px;
}
[class*="st-key-tabnav_"] .stButton>button { min-height: 56px; border-radius: 12px !important; box-shadow: none !important; }
[class*="st-key-tabnav_"] .stButton>button p { font-size: 14.5px !important; font-weight: 700 !important; color: inherit !important; letter-spacing: 0.03em; }
[class*="st-key-tabnav_"] .stButton>button[kind="secondary"], [class*="st-key-tabnav_"] [data-testid="stBaseButton-secondary"] {
  background: rgba(255,255,255,0.05) !important; border: 1px solid rgba(255,255,255,0.10) !important; color: #D5DDEC !important;
}
[class*="st-key-tabnav_"] .stButton>button[kind="secondary"]:hover { background: rgba(255,255,255,0.11) !important; border-color: rgba(255,138,61,0.6) !important; box-shadow: none !important; }
[class*="st-key-tabnav_"] .stButton>button[kind="primary"] { box-shadow: 0 8px 24px rgba(255,107,0,0.32) !important; }
[class*="st-key-tabnav_"] .stButton>button::after { display: none !important; }

/* ---- hero stat cards ---- */
.hs-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 4px 0 22px; }
@media (max-width: 760px) { .hs-grid { grid-template-columns: 1fr; } }
.hs-card { position: relative; overflow: hidden; display: flex; align-items: center; gap: 14px; padding: 16px 16px; border-radius: 18px;
  background: linear-gradient(145deg, rgba(255,255,255,0.08), rgba(255,255,255,0.025)); border: 1px solid var(--line-2); transition: border-color .2s, box-shadow .2s; }
.hs-card::before { content: ""; position: absolute; inset: 0; background: linear-gradient(100deg, transparent 30%, rgba(255,255,255,0.10) 50%, transparent 70%); background-size: 200% 100%; animation: auraSweep 5s linear infinite; pointer-events: none; }
.hs-card:hover { border-color: var(--hc, #FF8A3D); box-shadow: 0 0 28px color-mix(in srgb, var(--hc, #FF8A3D) 35%, transparent); }
.hs-card:hover .hs-ic { transform: rotate(-8deg) scale(1.1); }
.hs-ic { width: 50px; height: 50px; flex-shrink: 0; border-radius: 15px; display: flex; align-items: center; justify-content: center; transition: transform .25s ease;
  background: color-mix(in srgb, var(--hc, #FF8A3D) 20%, transparent); border: 1px solid color-mix(in srgb, var(--hc, #FF8A3D) 60%, transparent); animation: auraFloat 3.4s ease-in-out infinite; }
.hs-ic .material-symbols-outlined { font-size: 28px; color: var(--hc, #FF8A3D) !important; }
.hs-n { font-family: 'Sora', sans-serif; font-weight: 800; font-size: 30px; line-height: 1; color: #FFFFFF !important; }
.hs-l { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.14em; color: var(--tx2) !important; margin-top: 6px; text-transform: uppercase; }
.hs-stack { display: flex; margin-left: auto; padding-right: 6px; }
.hs-stack svg { width: 34px; height: 34px; border-radius: 50%; border: 2px solid #0E1422; margin-left: -12px; }

/* ---- big section headings (CAPS, icon, glow) ---- */
.sh { position: relative; display: flex; align-items: center; gap: 18px; margin: 34px 0 18px; padding-bottom: 16px; }
.sh::after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 2px; border-radius: 2px;
  background: linear-gradient(90deg, var(--a, #FF8A3D), rgba(255,255,255,0.05) 70%); }
.sh-ic { width: 60px; height: 60px; flex-shrink: 0; border-radius: 18px; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(145deg, color-mix(in srgb, var(--a) 38%, transparent), color-mix(in srgb, var(--a) 10%, transparent));
  border: 1px solid color-mix(in srgb, var(--a) 70%, transparent); box-shadow: 0 0 26px color-mix(in srgb, var(--a) 35%, transparent); animation: auraFloat 3.6s ease-in-out infinite; }
.sh-ic .material-symbols-outlined { font-size: 32px; color: #FFFFFF !important; }
.sh-t { font-family: 'Sora', sans-serif; font-weight: 800; font-size: clamp(19px, 2.4vw, 25px); letter-spacing: 0.12em; text-transform: uppercase; color: #FFFFFF !important; line-height: 1.2; }
.sh-s { font-size: 14.5px; line-height: 1.55; color: var(--tx2) !important; margin-top: 5px; }
[data-testid="stExpander"] summary p { text-transform: uppercase; letter-spacing: 0.09em; font-size: 13.5px !important; font-weight: 700 !important; color: #FFFFFF !important; }
[data-testid="stSelectbox"] label p { font-family: 'JetBrains Mono', monospace; font-size: 12px !important; font-weight: 700 !important; letter-spacing: 0.12em; text-transform: uppercase; color: var(--tx2) !important; }

/* ---- head-to-head compare ---- */
.vs-wrap { display: grid; grid-template-columns: minmax(0, 1fr) 84px minmax(0, 1fr); gap: 0; align-items: stretch; margin: 8px 0 18px; }
@media (max-width: 760px) { .vs-wrap { grid-template-columns: 1fr; gap: 10px; } .vs-mid { flex-direction: row !important; padding: 6px 0; } }
.vs-side { border-radius: 20px; overflow: hidden; background: rgba(15,20,32,0.92); border: 1px solid var(--line); }
.vs-side.a { border-top: 3px solid #FF8A3D; } .vs-side.b { border-top: 3px solid #5EE1F0; }
.vs-img { position: relative; height: 150px; } .vs-img svg { width: 100%; height: 100%; display: block; }
.vs-ring { top: 14px !important; right: 14px !important; width: 74px !important; height: 74px !important; }
.vs-ring b { font-size: 14px !important; } .vs-ring::before { inset: 6px !important; }
.vs-info { padding: 16px 18px 18px; }
.vs-tag { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.16em; }
.vs-side.a .vs-tag { color: #FF8A3D !important; } .vs-side.b .vs-tag { color: #5EE1F0 !important; }
.vs-name { font-family: 'Sora', sans-serif; font-size: 18px; font-weight: 800; color: #FFFFFF !important; margin: 6px 0 10px; line-height: 1.25; }
.vs-chips { display: flex; flex-wrap: wrap; gap: 8px; }
.vs-chip { font-size: 12px; font-weight: 600; padding: 5px 11px; border-radius: 999px; background: rgba(255,255,255,0.07); border: 1px solid var(--line); color: var(--tx) !important; }
.vs-mid { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; }
.vs-badge { width: 62px; height: 62px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-family: 'Sora', sans-serif; font-weight: 800; font-size: 20px; letter-spacing: 0.04em; color: #fff !important;
  background: linear-gradient(135deg, #FF6B00, #8B5CF6); box-shadow: 0 0 0 5px rgba(255,255,255,0.06), 0 0 30px rgba(255,107,0,0.5); animation: auraGlowPulse 2.4s ease-out infinite; }
.vs-diff { font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.08em; color: var(--tx2) !important; text-align: center; }
.vs-verdict { display: flex; gap: 16px; align-items: center; padding: 18px 20px; border-radius: 18px; margin-bottom: 18px;
  background: linear-gradient(120deg, rgba(255,107,0,0.16), rgba(94,225,240,0.10)); border: 1px solid rgba(255,138,61,0.45); }
.vs-verdict .material-symbols-outlined { font-size: 34px; color: #FFB27A !important; }
.vs-verdict b { display: block; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.16em; color: #FFB27A !important; text-transform: uppercase; margin-bottom: 4px; }
.vs-verdict span.t { font-size: 15px; line-height: 1.55; color: #FFFFFF !important; }
.vs-rows { display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 12px; }
.vs-row { padding: 16px 18px; border-radius: 16px; background: rgba(15,20,32,0.9); border: 1px solid var(--line); }
.vs-dim { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.vs-dim .material-symbols-outlined { font-size: 22px; }
.vs-dim b { font-family: 'Sora', sans-serif; font-size: 13px; font-weight: 800; letter-spacing: 0.09em; text-transform: uppercase; color: #FFFFFF !important; }
.vs-you { margin-left: auto; font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; padding: 3px 10px; border-radius: 999px; background: #FFFFFF; color: #0B1020 !important; letter-spacing: 0.06em; }
.vs-bar { position: relative; height: 26px; border-radius: 9px; background: rgba(255,255,255,0.07); margin-top: 8px; overflow: visible; display: flex; align-items: center; }
.vs-bar > span { display: block; height: 100%; border-radius: 9px; }
.vs-bar.a > span { background: linear-gradient(90deg, rgba(255,107,0,0.55), #FF8A3D); } .vs-bar.b > span { background: linear-gradient(90deg, rgba(94,225,240,0.5), #5EE1F0); }
.vs-bar em { position: absolute; left: 10px; font-style: normal; font-family: 'JetBrains Mono', monospace; font-size: 11.5px; font-weight: 700; color: #FFFFFF !important; text-shadow: 0 1px 3px rgba(0,0,0,0.95), 0 0 8px rgba(0,0,0,0.7); }
.vs-bar .you { position: absolute; top: -4px; bottom: -4px; width: 3px; border-radius: 2px; background: #FFFFFF; box-shadow: 0 0 10px #fff; }
.vs-bar .win { position: absolute; right: 8px; display: flex; align-items: center; gap: 4px; font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: 0.1em; color: #5EE0A0 !important; }
.vs-bar .win .material-symbols-outlined { font-size: 16px; color: #5EE0A0 !important; }
.vs-rules { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 12px; margin-top: 12px; }
.vs-rule { padding: 16px 18px; border-radius: 16px; background: rgba(15,20,32,0.9); border: 1px solid var(--line); }
.vs-rule.a { border-left: 3px solid #FF8A3D; } .vs-rule.b { border-left: 3px solid #5EE1F0; }
.vs-rule h5 { margin: 0 0 8px; font-family: 'JetBrains Mono', monospace; font-size: 11px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--tx2) !important; }
.vs-rule li { font-size: 13.5px; line-height: 1.55; color: var(--tx) !important; margin: 4px 0; }

/* ---- panel view ---- */
.chain-flow { display: flex; flex-wrap: wrap; align-items: stretch; gap: 10px; margin: 6px 0 16px; }
.chain-node { flex: 1 1 200px; min-width: 190px; display: flex; align-items: center; gap: 14px; padding: 16px 18px; border-radius: 16px; background: rgba(255,255,255,0.05); border: 1px solid var(--line-2); transition: border-color .2s, box-shadow .2s; }
.chain-node:hover { border-color: var(--cn); box-shadow: 0 0 24px color-mix(in srgb, var(--cn) 35%, transparent); }
.chain-node .ci { width: 48px; height: 48px; flex-shrink: 0; border-radius: 14px; display: flex; align-items: center; justify-content: center; background: color-mix(in srgb, var(--cn) 20%, transparent); border: 1px solid color-mix(in srgb, var(--cn) 65%, transparent); }
.chain-node .ci .material-symbols-outlined { font-size: 26px; color: var(--cn) !important; }
.chain-node .cl { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: 0.14em; color: var(--tx3) !important; text-transform: uppercase; }
.chain-node .cn { font-family: 'Sora', sans-serif; font-size: 14.5px; font-weight: 800; color: #FFFFFF !important; margin-top: 3px; word-break: break-word; }
.chain-node.leaf { background: linear-gradient(135deg, rgba(255,107,0,0.22), rgba(255,255,255,0.04)); }
.chain-arrow { display: flex; align-items: center; color: #FF8A3D !important; } .chain-arrow .material-symbols-outlined { font-size: 30px; color: #FF8A3D !important; animation: auraFloat 1.6s ease-in-out infinite; }
@media (max-width: 760px) { .chain-arrow { display: none; } }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; }
.kpi { padding: 18px; border-radius: 16px; background: rgba(15,20,32,0.92); border: 1px solid var(--line); position: relative; overflow: hidden; transition: border-color .2s, box-shadow .2s; }
.kpi:hover { border-color: var(--kc); box-shadow: 0 0 26px color-mix(in srgb, var(--kc) 30%, transparent); }
.kpi::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px; background: var(--kc); }
.kpi .kh { display: flex; align-items: center; gap: 9px; font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.12em; color: var(--tx2) !important; text-transform: uppercase; }
.kpi .kh .material-symbols-outlined { font-size: 22px; color: var(--kc) !important; }
.kpi .kv { font-family: 'Sora', sans-serif; font-size: 32px; font-weight: 800; color: #FFFFFF !important; margin-top: 12px; line-height: 1; }
.kpi .ks { font-size: 12.5px; color: var(--tx3) !important; margin-top: 8px; line-height: 1.4; }
.kpi .kbar { height: 7px; border-radius: 999px; background: rgba(255,255,255,0.09); margin-top: 12px; position: relative; overflow: hidden; }
.kpi .kbar span { display: block; height: 100%; border-radius: 999px; background: var(--kc); }
.rules-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(330px, 1fr)); gap: 12px; }
.rule-card { display: flex; gap: 14px; padding: 16px 18px; border-radius: 16px; background: rgba(15,20,32,0.92); border: 1px solid var(--line); counter-increment: rc; }
.rule-card .rn { width: 38px; height: 38px; flex-shrink: 0; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-family: 'JetBrains Mono', monospace; font-weight: 700; font-size: 14px; background: rgba(139,92,246,0.2); border: 1px solid rgba(167,139,250,0.55); color: #D8CCFF !important; }
.rule-card .rt { font-family: 'Sora', sans-serif; font-size: 13.5px; font-weight: 800; letter-spacing: 0.07em; text-transform: uppercase; color: #FFFFFF !important; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.rule-card .rb { font-size: 13.5px; line-height: 1.55; color: var(--tx2) !important; margin-top: 4px; }
.wm-strengths { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 16px; }
.wm-str { display: inline-flex; align-items: center; gap: 10px; padding: 10px 16px 10px 12px; border-radius: 14px; font-size: 14px; font-weight: 700; color: #FFFFFF !important; background: color-mix(in srgb, var(--sk) 16%, transparent); border: 1px solid color-mix(in srgb, var(--sk) 60%, transparent); }
.wm-str .material-symbols-outlined { font-size: 22px; color: var(--sk) !important; }
.wm-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; }
.wm-cell { padding: 13px 15px; border-radius: 13px; background: rgba(255,255,255,0.045); border: 1px solid var(--line); }
.wm-cell .wl { font-family: 'JetBrains Mono', monospace; font-size: 10px; font-weight: 700; letter-spacing: 0.12em; color: var(--tx3) !important; text-transform: uppercase; }
.wm-cell .wv { font-size: 14.5px; font-weight: 700; color: #FFFFFF !important; margin-top: 5px; line-height: 1.35; }

/* ---- AURA advisor chatbot ---- */
div[data-testid="stPopover"] > button {
  background: linear-gradient(135deg, #FF6B00, #E8467C 55%, #8B5CF6) !important; border: 1px solid rgba(255,255,255,0.45) !important; height: 52px !important; min-width: 176px !important;
  box-shadow: 0 12px 34px rgba(255,107,0,0.5), inset 0 1px 0 rgba(255,255,255,0.35) !important; animation: auraGlowPulse 2.6s ease-out infinite;
}
div[data-testid="stPopover"] > button:hover { filter: brightness(1.1); border-color: #fff !important; }
div[data-testid="stPopover"] > button p, div[data-testid="stPopover"] > button span { color: #FFFFFF !important; font-size: 13px !important; letter-spacing: 0.1em; }
div[data-testid="stPopoverBody"] {
  width: min(460px, 92vw) !important; padding: 0 !important;
  background: radial-gradient(520px 260px at 0% 0%, rgba(255,107,0,0.20), transparent 65%), radial-gradient(420px 260px at 100% 100%, rgba(139,92,246,0.22), transparent 62%), rgba(11,14,26,0.97) !important;
  border: 1px solid rgba(255,255,255,0.22) !important; box-shadow: 0 30px 80px rgba(0,0,0,0.65), 0 0 40px rgba(255,107,0,0.15) !important;
}
div[data-testid="stPopoverBody"] > div { padding: 18px 18px 14px !important; }
.chat-hero { position: relative; overflow: hidden; display: flex; align-items: center; gap: 16px; padding: 16px 18px; margin: -2px 0 14px; border-radius: 18px;
  background: linear-gradient(130deg, rgba(255,107,0,0.30), rgba(139,92,246,0.26)); border: 1px solid rgba(255,255,255,0.28); }
.chat-hero::before { content: ""; position: absolute; inset: 0; background: linear-gradient(100deg, transparent 30%, rgba(255,255,255,0.16) 50%, transparent 70%); background-size: 200% 100%; animation: auraSweep 4.5s linear infinite; pointer-events: none; }
.chat-hero .nm { font-family: 'Sora', sans-serif; font-size: 16px; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase; color: #FFFFFF !important; }
.chat-hero .st { display: flex; align-items: center; gap: 7px; margin-top: 5px; font-family: 'JetBrains Mono', monospace; font-size: 11px; font-weight: 700; letter-spacing: 0.08em; color: #C9F5DD !important; }
.chat-hero .st i { width: 8px; height: 8px; border-radius: 50%; background: #34D399; animation: auraStatusPing 1.6s ease-out infinite; }
.chat-welcome { padding: 16px 18px; border-radius: 18px; background: rgba(255,255,255,0.07); border: 1px solid rgba(255,255,255,0.18); margin-bottom: 12px; }
.chat-welcome h4 { margin: 0 0 6px; font-family: 'Sora', sans-serif; font-size: 20px; font-weight: 800; color: #FFFFFF !important; line-height: 1.25; letter-spacing: -0.01em; }
.chat-welcome h4 em { font-style: normal; color: #FFB27A !important; }
.chat-welcome p { margin: 0; font-size: 14px; line-height: 1.6; color: #D5DDEC !important; }
.chat-sec { font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.16em; color: #AAB6CC !important; text-transform: uppercase; margin: 14px 2px 8px; }
[class*="st-key-chat_starters"] .stButton>button { min-height: 58px !important; font-size: 13px !important; text-align: left; justify-content: flex-start; letter-spacing: 0.01em;
  background: rgba(255,255,255,0.08) !important; border: 1px solid rgba(255,255,255,0.22) !important; color: #FFFFFF !important; box-shadow: none !important; }
[class*="st-key-chat_starters"] .stButton>button p { font-size: 13px !important; line-height: 1.35; text-align: left; color: #FFFFFF !important; }
[class*="st-key-chat_starters"] .stButton>button:hover { border-color: #FF8A3D !important; background: rgba(255,107,0,0.18) !important; box-shadow: 0 0 22px rgba(255,107,0,0.28) !important; }
.chat-bubble-user { background: linear-gradient(135deg, #FF6B00, #FF9A3D) !important; border-radius: 18px 18px 4px 18px !important; padding: 11px 16px !important; margin: 10px 0 10px 44px !important; font-size: 14.5px !important; font-weight: 600 !important; color: #FFFFFF !important; text-align: left !important; box-shadow: 0 8px 22px rgba(255,107,0,0.32); }
.bot-hd { display: flex; align-items: center; gap: 9px; margin-bottom: 6px; font-family: 'JetBrains Mono', monospace; font-size: 10.5px; font-weight: 700; letter-spacing: 0.14em; color: #FFB27A !important; text-transform: uppercase; }
.bot-hd .av { position: relative; width: 24px; height: 24px; border-radius: 50%; background: #FF6B00; border: 2px solid #fff; display: inline-block; box-shadow: 0 0 12px rgba(255,107,0,0.7); }
.bot-hd .av::after { content: ""; position: absolute; left: 50%; top: 50%; width: 7px; height: 7px; margin: -3.5px 0 0 -3.5px; border-radius: 50%; background: #18181B; }
.bot-hd .en { margin-left: auto; color: #8FA0BC !important; letter-spacing: 0.06em; text-transform: none; }
div[data-testid="stPopoverBody"] [data-testid="stVerticalBlockBorderWrapper"] { background: rgba(255,255,255,0.075) !important; border: 1px solid rgba(255,255,255,0.20) !important; border-left: 3px solid #FF8A3D !important; border-radius: 6px 18px 18px 18px !important; padding: 12px 15px !important; }
div[data-testid="stPopoverBody"] p, div[data-testid="stPopoverBody"] li { font-size: 14.5px !important; line-height: 1.65 !important; color: #F1F5FC !important; }
div[data-testid="stPopoverBody"] form [data-testid="stFormSubmitButton"] button { background: linear-gradient(135deg, #FF6B00, #E8467C) !important; min-height: 44px !important; border-radius: 14px !important; }
div[data-testid="stPopoverBody"] input { min-height: 44px; font-size: 14.5px !important; }
.aura-typing-box { display: flex; align-items: center; gap: 12px; padding: 12px 16px; margin: 10px 0; border-radius: 16px; font-family: 'JetBrains Mono', monospace; font-size: 12.5px; font-weight: 700; letter-spacing: 0.06em;
  background: linear-gradient(120deg, rgba(255,107,0,0.22), rgba(139,92,246,0.2)); border: 1px solid rgba(255,255,255,0.28); color: #FFFFFF !important; }
.aura-dots span { display: inline-block; width: 9px; height: 9px; margin: 0 3px; border-radius: 50%; background: linear-gradient(135deg, #FF8A3D, #FF4FA0); animation: auraDot 1.2s infinite ease-in-out both; }
.aura-dots span:nth-child(2) { animation-delay: .15s; } .aura-dots span:nth-child(3) { animation-delay: .3s; }
/* v27 readability + layout */
.hs-ic { width: 40px; height: 40px; border-radius: 12px; }
.hs-ic .material-symbols-outlined { font-size: 22px; }
.step-box { border-top: 3px solid var(--sc) !important; }
.step-ic { width: 42px; height: 42px; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: color-mix(in srgb, var(--sc) 18%, transparent); }
.step-ic .material-symbols-outlined { font-size: 24px; color: var(--sc) !important; }
.step-num { font-size: 13px; color: var(--sc) !important; }
.step-txt { font-size: 15px; }
.why-sec { font-size: 14px; color: #FFFFFF !important; letter-spacing: 0.1em; }
.sk-rank { font-size: 12.5px; padding: 5px 12px; }
.sk-sub, .sk-desc { font-size: 14px; color: var(--tx2) !important; }
.opt-sub { font-size: 14px; color: var(--tx2) !important; }
.course-title { font-size: 16.5px; }
.course-cluster { font-size: 12px; }
.course-desc { font-size: 14.5px; color: var(--tx2) !important; display: block; overflow: visible; }
.course-pill { font-size: 13px; }
.course-foot { font-size: 12.5px; white-space: normal; overflow: visible; color: var(--tx2) !important; line-height: 1.5; }
.vs-rows { grid-template-columns: repeat(auto-fit, minmax(min(330px, 100%), 1fr)); }
.vs-lab { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 28px; margin-top: 10px; }
.vs-lab em { font-style: normal; font-weight: 700; font-size: 14px; color: #FFFFFF !important; }
.vs-lab .win { display: inline-flex; align-items: center; gap: 5px; padding: 3px 10px; border-radius: 999px; background: #0F5132; border: 1px solid #5EE0A0; font-size: 12px; font-weight: 700; letter-spacing: 0.06em; color: #FFFFFF !important; }
.vs-lab .win .material-symbols-outlined { font-size: 15px; color: #5EE0A0 !important; }
.vs-bar { height: 14px; margin-top: 4px; }
.t5-list { display: grid; grid-auto-rows: 1fr; gap: 8px; }
.t5 { display: grid; grid-template-columns: 44px minmax(0,1.3fr) minmax(0,1fr) 80px; align-items: center; column-gap: 14px; padding: 10px 16px; border-radius: 14px; background: rgba(15,20,32,0.92); border: 1px solid var(--line); }
.t5 h3 { margin: 0; padding: 0; font-size: 16px; line-height: 1.3; color: #FFFFFF !important; }
.t5-meta, .t5-tag { font-size: 13px; line-height: 1.45; color: var(--tx2) !important; }
.t5-pct { text-align: right; font-weight: 800; font-size: 21px; color: #6EA8FF !important; }
.t5 .meter { grid-column: 1 / -1; height: 5px; margin-top: 6px; }
.chain-flow { display: grid; grid-template-columns: minmax(0,1fr) 32px minmax(0,1fr) 32px minmax(0,1fr); gap: 8px; }
.chain-node { min-width: 0; flex-direction: column; text-align: center; justify-content: flex-start; }
.chain-node .cl { font-size: 12px; color: var(--tx2) !important; }
.chain-node .cn { font-size: 14px; overflow-wrap: anywhere; }
.chain-arrow { justify-content: center; }
.kpi-grid { display: grid; grid-template-columns: repeat(6, minmax(0,1fr)); gap: 12px; }
.kpi-grid .kpi { grid-column: span 2; }
.kpi-grid .kpi:nth-child(n+4) { grid-column: span 3; }
.kpi .kh, .kpi .ks { font-size: 13px; color: var(--tx2) !important; }
@media (max-width: 720px) {
  .t5 { grid-template-columns: 40px minmax(0,1fr) auto; }
  .t5-tag { grid-column: 1 / -1; grid-row: 2; margin-top: 4px; }
  .chain-flow { grid-template-columns: minmax(0,1fr); }
  .chain-arrow .material-symbols-outlined { transform: rotate(90deg); animation: none; }
  .kpi-grid .kpi, .kpi-grid .kpi:nth-child(n+4) { grid-column: 1 / -1; }
}
/* v28 */
.hs-grid { gap: 10px; margin-bottom: 16px; }
.hs-card { padding: 9px 12px; gap: 10px; border-radius: 13px; }
.hs-ic { width: 32px; height: 32px; border-radius: 9px; }
.hs-ic .material-symbols-outlined { font-size: 18px; }
.hs-n { font-size: 20px; }
.hs-l { font-size: 11px; letter-spacing: 0.06em; margin-top: 3px; }
.sk-card.top { padding-top: 48px; }
.sk-card.top .sk-pct { margin-top: 0; }
.sk-rank { top: 11px; right: 14px; }
[class*="st-key-qopt_"] { padding: 10px !important; border-radius: 16px !important; background: linear-gradient(160deg, rgba(30,39,62,0.95), rgba(14,19,32,0.95)) !important; transition: border-color .2s, box-shadow .2s; }
[class*="st-key-qopt_"]:hover { border-color: #FF8A3D !important; box-shadow: 0 0 22px rgba(255,138,61,0.28); }
[class*="st-key-qopt_"]:has(.opt.sel) { border-color: #FF6B00 !important; box-shadow: 0 0 24px rgba(255,107,0,0.4); }
[class*="st-key-qopt_"] .opt, [class*="st-key-qopt_"] .opt.sel { display: grid; grid-template-columns: 46px minmax(0,1fr); grid-auto-rows: min-content; align-content: center; column-gap: 12px; min-height: 76px; margin: 0; padding: 0; background: none; border: 0; }
[class*="st-key-qopt_"] .opt > div:first-child { grid-row: 1 / span 3; flex-direction: column; justify-content: center !important; margin: 0 !important; }
[class*="st-key-qopt_"] .opt-ic { width: 46px; height: 46px; border-radius: 13px; background: color-mix(in srgb, var(--a) 20%, transparent); border-color: color-mix(in srgb, var(--a) 55%, transparent); }
[class*="st-key-qopt_"] .opt-ic span { font-size: 24px !important; }
[class*="st-key-qopt_"] .opt-ttl { font-size: 15.5px; align-self: end; }
[class*="st-key-qopt_"] .opt-pick { font-size: 9px; padding: 2px 5px; white-space: nowrap; }
[class*="st-key-qopt_"] .stButton>button { min-height: 40px; }
</style>
"""


# =============================================================================
# 2B. GOOGLE MATERIAL SYMBOLS & CLEAN ENTERPRISE CARDS FOR ALL 10 QUESTIONS
# =============================================================================

STRAND_VISUAL_META = {
    "STEM": {
        "title": "STEM",
        "subtitle": "Science, Technology, Engineering & Math",
        "accent": "#38BDF8",
        "g_icon": "biotech",
        "careers": "Engineering · Nursing · MedTech · Data",
    },
    "TVL-ICT": {
        "title": "TVL - ICT",
        "subtitle": "Programming, Animation & Tech",
        "accent": "#818CF8",
        "g_icon": "terminal",
        "careers": "BSIT · Computer Science · Cybersecurity",
    },
    "ABM": {
        "title": "ABM",
        "subtitle": "Accountancy, Business & Management",
        "accent": "#34D399",
        "g_icon": "account_balance",
        "careers": "Accountancy (CPA) · Finance · Business",
    },
    "HUMSS": {
        "title": "HUMSS",
        "subtitle": "Humanities & Social Sciences",
        "accent": "#F472B6",
        "g_icon": "psychology",
        "careers": "Psychology · Pre-Law · Education · Comm",
    },
    "Arts & Design": {
        "title": "Arts & Design",
        "subtitle": "Drawing, Media, Music & Theater",
        "accent": "#FBBF24",
        "g_icon": "palette",
        "careers": "Multimedia Arts · Architecture · Game Art",
    },
    "TVL-IA/HE": {
        "title": "TVL - IA / HE",
        "subtitle": "Culinary, Tourism, Drafting & Electronics",
        "accent": "#FB923C",
        "g_icon": "handyman",
        "careers": "Hospitality · Tourism · Industrial Tech",
    },
    "GAS": {
        "title": "GAS",
        "subtitle": "General Academic Strand (Exploratory)",
        "accent": "#A78BFA",
        "g_icon": "explore",
        "careers": "Flexible · Multi-Field College Options",
    },
}

# Exact 1-to-1 Google Material Symbol + Accent Color for every choice in Q2–Q10
CHOICE_GOOGLE_ICONS = {
    "q2": [
        ("code", "#38BDF8"),               # Software & Systems (computers, coding, websites)
        ("calculate", "#34D399"),          # Quantitative & Data (compute, budget, math puzzles)
        ("brush", "#FBBF24"),              # Visual & Spatial Design (drawing, video/photo edit, art)
        ("build", "#FB923C"),              # Hardware & Construction (assemble, kumpuni, models)
        ("medical_services", "#F472B6"),   # Health & Behavioral Care (health, medicine, psych)
        ("storefront", "#A78BFA"),         # Leadership & Enterprise (benta online, business, events)
        ("menu_book", "#60A5FA"),          # Teaching & Communication (tutor, stories, payo)
    ],
    "q3": [
        ("functions", "#38BDF8"),          # Advanced Calculus & Physics (Heavy Math & Physics)
        ("data_object", "#818CF8"),        # Discrete Math & Algorithms (Logic & Coding Math)
        ("bar_chart", "#34D399"),          # Statistics & Probability (Graphs, surveys, research)
        ("payments", "#FBBF24"),           # Accounting & Financial Math (Business & Money Math)
        ("developer_mode", "#60A5FA"),     # Applied Computing Logic (Basic Programming Logic)
        ("auto_stories", "#F472B6"),       # Basic / Applied (Writing, design, health, hospitality)
    ],
    "q4": [
        ("account_tree", "#38BDF8"),       # Algorithmic (step-by-step logic / automate / code)
        ("science", "#34D399"),            # Empirical / Scientific (research, test, proof)
        ("architecture", "#FB923C"),       # Structural & Spatial (itayo, idrawing, buuin)
        ("fact_check", "#FBBF24"),         # Systematic & Audit (records, checklist, detalye)
        ("diversity_1", "#F472B6"),        # Human-Centered (kinakausap, iniintindi ang tao)
        ("trending_up", "#A78BFA"),        # Strategic / Executive (diskarte, plano, buong team)
        ("design_services", "#60A5FA"),    # Creative Synthesis (visuals, layout, storytelling)
    ],
    "q5": [
        ("cloud_sync", "#38BDF8"),         # Computing & Cloud Stack (Python, SQL, Git, AI)
        ("square_foot", "#FB923C"),        # Engineering CAD & Lab Gear (Blueprints, AutoCAD, 3D)
        ("photo_camera", "#FBBF24"),       # Creative & 3D Studio Suite (Photoshop, Figma, Blender)
        ("stethoscope", "#F472B6"),        # Clinical & Medical Protocols (Stethoscope, Microscopes)
        ("table_chart", "#34D399"),        # Financial & ERP Systems (Excel, Accounting Ledgers)
        ("campaign", "#A78BFA"),           # Business & Growth Suite (Social Media Analytics, Pitch)
        ("gavel", "#60A5FA"),              # Educational & Psych Assessment (Teaching, Psych, Legal)
    ],
    "q6": [
        ("laptop_mac", "#38BDF8"),         # Remote / Global Tech (Tech Company / WFH)
        ("engineering", "#FB923C"),        # Field Sites, Plants & Studios (Construction, Factories)
        ("local_hospital", "#F472B6"),     # Hospitals & Clinical Care (Hospitals, Clinics, Pharmacy)
        ("school", "#60A5FA"),             # Academe, HR & Counseling (Schools, Guidance, Gov)
        ("corporate_fare", "#34D399"),     # Corporate & Finance (Corporate Offices, Banks, Firms)
        ("flight_takeoff", "#FBBF24"),     # Hospitality & Tourism (Hotels, Resorts, Airlines, Cruise)
        ("movie_filter", "#A78BFA"),       # Creative & Design Studios (Media, Animation, Game Studios)
    ],
    "q7": [
        ("memory", "#38BDF8"),             # Technical Architect (Tech / Logic Brain)
        ("construction", "#FB923C"),       # Hands-On Maker (prototype, model, physical output)
        ("record_voice_over", "#A78BFA"),  # Executive Presenter (Leader / Presenter)
        ("checklist", "#34D399"),          # Data & Audit Officer (Organizer / Checker)
        ("draw", "#FBBF24"),               # Creative Director (Designer / Editor)
        ("groups", "#F472B6"),             # People & Care Lead (Interviewer / People Person)
    ],
    "q8": [
        ("verified", "#34D399"),           # PRC Board Preferred (Licensed Professional)
        ("rocket_launch", "#38BDF8"),      # Non-Board Preferred (Skills & portfolio agad)
        ("all_inclusive", "#A78BFA"),      # Flexible (Kahit alin basta bagay)
    ],
    "q9": [
        ("bolt", "#38BDF8"),               # 4 Years Standard (Graduate & work agad)
        ("apartment", "#FBBF24"),          # 5+ Years Extended (Architecture + Apprenticeship)
        ("health_and_safety", "#F472B6"),  # 4 Years + Board/Clinical (Hospital Duty / Board Review)
    ],
    "q10": [
        ("smart_toy", "#38BDF8"),          # Tech & AI Innovation (apps, games, AI, cybersecurity)
        ("domain", "#FB923C"),             # Infrastructure & Engineering (gusali, tulay, machines)
        ("volunteer_activism", "#F472B6"), # Healthcare & Human Dev (pasyente, mental health, teacher)
        ("workspace_premium", "#34D399"),  # Business & Finance Leadership (CPA, manager, hotel/airline)
        ("auto_awesome", "#FBBF24"),       # Creative & Spatial Mastery (architect, filmmaker, artist)
        ("biotech", "#818CF8"),            # Research & Data Discovery (medical/scientific/data)
    ],
}

STEP_TAG_LABELS = {
    "q2": "Hobby & Interest",
    "q3": "Math Comfort",
    "q4": "Problem-Solving Style",
    "q5": "Domain Tools",
    "q6": "Work Environment",
    "q7": "Team Role",
    "q8": "Licensure Track",
    "q9": "Study Duration",
    "q10": "Career Vision",
}


def get_choice_card_visuals(q_id: str, idx: int, ch: dict) -> dict:
    if q_id == "q1":
        strand_key = ch["slot_assert"][1]
        meta = STRAND_VISUAL_META.get(strand_key, STRAND_VISUAL_META["GAS"])
        return {
            "title": meta["title"],
            "subtitle": meta["subtitle"],
            "tag": meta["careers"],
            "accent": meta["accent"],
            "g_icon": meta["g_icon"],
            "btn": f"Select {meta['title']}",
        }

    icon_pairs = CHOICE_GOOGLE_ICONS.get(q_id, [("lightbulb", "#38BDF8")])
    g_icon, accent = icon_pairs[idx % len(icon_pairs)]

    raw_label = ch["label"].lstrip("⌨ ").strip()
    slot_tag = ch["slot_assert"][1]

    if " — " in raw_label:
        parts = raw_label.split(" — ", 1)
        title = parts[0].strip()
        subtitle = parts[1].strip()
    elif " (" in raw_label and raw_label.endswith(")"):
        parts = raw_label[:-1].split(" (", 1)
        title = parts[0].strip()
        subtitle = parts[1].strip()
    else:
        title = slot_tag
        subtitle = raw_label

    short_btn = title if len(title) <= 28 else f"Option {chr(65 + idx)}"
    tag_prefix = STEP_TAG_LABELS.get(q_id, "Profile Trait")
    return {
        "title": title,
        "subtitle": subtitle,
        "tag": f"{tag_prefix}: {slot_tag}",
        "accent": accent,
        "g_icon": g_icon,
        "btn": f"Select {short_btn}",
    }


AURA_HERO_LOGO_HTML = '<!doctype html><html><head><meta charset="utf-8"><style>\nhtml,body{margin:0;height:100%;background:transparent;overflow:hidden;font-family:\'Sora\',system-ui,sans-serif}\n@keyframes spin{to{transform:rotate(360deg)}}\n@keyframes morph{0%,100%{border-radius:58% 42% 55% 45%/48% 56% 44% 52%}25%{border-radius:42% 58% 40% 60%/58% 42% 58% 42%}50%{border-radius:50% 50% 38% 62%/40% 60% 40% 60%}75%{border-radius:36% 64% 52% 48%/52% 38% 62% 48%}}\n@keyframes bounce{0%,100%{transform:translateY(0) scale(1,1) rotate(-3deg)}18%{transform:translateY(3px) scale(1.1,.9)}42%{transform:translateY(-12px) scale(.93,1.08) rotate(4deg)}60%{transform:translateY(0) scale(1.07,.93)}78%{transform:translateY(-3px) scale(.99,1.02)}}\n@keyframes pulse{0%,100%{transform:scale(.8);opacity:.7}50%{transform:scale(1.25);opacity:1}}\n@keyframes ping{0%{transform:scale(.6);opacity:.8}100%{transform:scale(2.4);opacity:0}}\n@keyframes blink{50%{opacity:0}}\n@keyframes squish{0%{transform:scale(1)}25%{transform:scale(1.3,.7)}55%{transform:scale(.8,1.25)}100%{transform:scale(1)}}\n.stage{position:relative;box-sizing:border-box;padding-bottom:30px;width:100%;height:100%;display:flex;align-items:center;justify-content:center;cursor:pointer;-webkit-tap-highlight-color:transparent}\n.ring{position:absolute;border-radius:50%;border:1px dashed rgba(110,168,255,.38)}\n.r1{width:236px;height:236px;animation:spin 26s linear infinite}\n.r2{width:304px;height:304px;border-color:rgba(255,255,255,.12);animation:spin 40s linear infinite reverse}\n.orbit{position:absolute;width:0;height:0;animation:spin 24s linear infinite}\n.slot{position:absolute;left:0;top:0;width:0;height:0}\n.cc{animation:spin 24s linear infinite reverse}\n.chip{position:absolute;left:0;top:0;transform:translate(-50%,-50%);padding:5px 11px;border-radius:999px;background:rgba(14,19,32,.78);border:1px solid rgba(255,255,255,.18);color:#EAF0FB;font:700 11px \'JetBrains Mono\',monospace;letter-spacing:.06em;white-space:nowrap;transition:.25s}\n.stage:hover .chip{border-color:rgba(255,138,61,.7);color:#FFB27A}\n.glow{position:absolute;width:210px;height:210px;border-radius:50%;background:radial-gradient(circle,rgba(255,107,0,.35),transparent 68%);filter:blur(6px)}\n.pingring{position:absolute;width:150px;height:150px;border-radius:50%;border:2px solid #FF8A3D;opacity:0;animation:ping 2.8s ease-out infinite}\n.blobwrap{position:relative}\n.blob{width:148px;height:148px;background:#FF6B00;border:3px solid rgba(255,255,255,.92);box-shadow:0 0 0 6px rgba(255,107,0,.18),0 16px 44px rgba(255,107,0,.5);animation:morph 5s ease-in-out infinite,bounce 2.8s ease-in-out infinite;display:flex;align-items:center;justify-content:center}\n.stage:hover .blob{animation-duration:1.6s,.8s;background:#FF8A1F}\n.blobwrap.sq{animation:squish .5s ease-out}\nsvg{width:98px;height:98px;overflow:visible}\n.nd{transform-box:fill-box;transform-origin:center;animation:pulse 1.9s ease-in-out infinite}\n.n2{animation-delay:.4s}.n3{animation-delay:.8s}.n4{animation-delay:1.2s}\n.orb{transform-box:fill-box;transform-origin:center;animation:spin 8s linear infinite}\n.cap{position:absolute;bottom:6px;left:0;right:0;text-align:center;font:700 10.5px \'JetBrains Mono\',monospace;letter-spacing:.12em;color:#8793AB}\n.cap b{color:#FF8A3D;animation:blink 1s steps(2) infinite}\n.spark{position:absolute;left:50%;top:50%;width:8px;height:8px;border-radius:50%;pointer-events:none}\n</style></head><body>\n<div class="stage" id="st">\n  <div class="ring r2"></div><div class="ring r1"></div>\n  <div class="orbit">\n    <div class="slot" style="transform:rotate(0deg) translateX(152px)"><div class="cc"><div class="chip" style="transform:translate(-50%,-50%) rotate(0deg)">STEM</div></div></div>\n    <div class="slot" style="transform:rotate(72deg) translateX(152px)"><div class="cc"><div class="chip" style="transform:translate(-50%,-50%) rotate(-72deg)">ABM</div></div></div>\n    <div class="slot" style="transform:rotate(144deg) translateX(152px)"><div class="cc"><div class="chip" style="transform:translate(-50%,-50%) rotate(-144deg)">HUMSS</div></div></div>\n    <div class="slot" style="transform:rotate(216deg) translateX(152px)"><div class="cc"><div class="chip" style="transform:translate(-50%,-50%) rotate(-216deg)">TVL-ICT</div></div></div>\n    <div class="slot" style="transform:rotate(288deg) translateX(152px)"><div class="cc"><div class="chip" style="transform:translate(-50%,-50%) rotate(-288deg)">ARTS</div></div></div>\n  </div>\n  <div class="glow"></div><div class="pingring"></div>\n  <div class="blobwrap" id="bw"><div class="blob">\n    <svg viewBox="0 0 100 100" fill="none">\n      <g class="orb"><circle cx="50" cy="50" r="42" stroke="#18181B" stroke-width="2.4" stroke-dasharray="4 6" opacity=".5"/></g>\n      <path d="M50 50L22 22M50 50L78 22M50 50L22 78M50 50L78 78" stroke="#18181B" stroke-width="4" stroke-linecap="round"/>\n      <circle class="nd" cx="22" cy="22" r="8" fill="#FEF08A" stroke="#18181B" stroke-width="3.4"/>\n      <circle class="nd n2" cx="78" cy="22" r="8" fill="#fff" stroke="#18181B" stroke-width="3.4"/>\n      <circle class="nd n3" cx="22" cy="78" r="8" fill="#fff" stroke="#18181B" stroke-width="3.4"/>\n      <circle class="nd n4" cx="78" cy="78" r="8" fill="#FEF08A" stroke="#18181B" stroke-width="3.4"/>\n      <circle cx="50" cy="50" r="15" fill="#fff" stroke="#18181B" stroke-width="4.4"/>\n      <circle id="pupil" cx="50" cy="50" r="6" fill="#18181B"/>\n    </svg></div></div>\n  <div class="cap">AURA CORE · ONLINE<b>_</b></div>\n</div>\n<script>\n(function(){\n  var st=document.getElementById(\'st\'), bw=document.getElementById(\'bw\'), pu=document.getElementById(\'pupil\');\n  function look(cx,cy){\n    var r=bw.getBoundingClientRect(); var ox=r.left+r.width/2, oy=r.top+r.height/2;\n    var dx=cx-ox, dy=cy-oy, d=Math.sqrt(dx*dx+dy*dy)||1, m=Math.min(7,d/22);\n    pu.setAttribute(\'cx\',50+dx/d*m); pu.setAttribute(\'cy\',50+dy/d*m);\n  }\n  document.addEventListener(\'mousemove\',function(e){look(e.clientX,e.clientY)});\n  try{\n    var fe=window.frameElement;\n    window.parent.document.addEventListener(\'mousemove\',function(e){\n      var f=fe.getBoundingClientRect(); look(e.clientX-f.left,e.clientY-f.top);\n    });\n  }catch(err){}\n  var cols=[\'#FF6B00\',\'#FEF08A\',\'#6EA8FF\',\'#5EE1F0\',\'#FFFFFF\'];\n  st.addEventListener(\'click\',function(){\n    bw.classList.remove(\'sq\'); void bw.offsetWidth; bw.classList.add(\'sq\');\n    for(var i=0;i<18;i++){\n      var s=document.createElement(\'div\'); s.className=\'spark\'; s.style.background=cols[i%cols.length]; st.appendChild(s);\n      var a=Math.random()*Math.PI*2, dist=80+Math.random()*90;\n      s.animate([{transform:\'translate(-50%,-50%) scale(1)\',opacity:1},{transform:\'translate(calc(-50% + \'+Math.cos(a)*dist+\'px),calc(-50% + \'+Math.sin(a)*dist+\'px)) scale(.2)\',opacity:0}],{duration:700+Math.random()*400,easing:\'cubic-bezier(.2,.8,.3,1)\'}).onfinish=(function(el){return function(){el.remove()}})(s);\n    }\n  });\n})();\n</script></body></html>'
_AURA_FX_CSS = """
.halo{position:absolute;width:190px;height:190px;border-radius:50%;background:conic-gradient(transparent,#FF8A3D,transparent 35%,transparent 50%,#5EE1F0,transparent 85%);-webkit-mask:radial-gradient(circle,transparent 62%,#000 64%);mask:radial-gradient(circle,transparent 62%,#000 64%);animation:spin 4s linear infinite;pointer-events:none}
.wave{position:absolute;width:160px;height:160px;border-radius:50%;border:2px solid #5EE1F0;opacity:0;animation:ping 2.8s ease-out 1.4s infinite;pointer-events:none}
.spark{position:absolute;width:5px;height:5px;border-radius:50%;background:#FFD1A8;box-shadow:0 0 10px 2px #FF8A3D;animation:twinkle 3s ease-in-out infinite;pointer-events:none}
@keyframes twinkle{0%,100%{opacity:0;transform:translateY(8px) scale(.5)}50%{opacity:1;transform:translateY(-8px) scale(1.2)}}
@media (prefers-reduced-motion:reduce){.halo,.wave,.spark{animation:none}}
"""
_AURA_FX_JS = """<script>(function(){var t=document.querySelector('.stage');if(!t)return;
function add(c){var e=document.createElement('i');e.className=c;t.appendChild(e);return e}
add('halo');add('wave');
for(var i=0;i<18;i++){var a=i*2.4,r=100+(i%5)*16,e=add('spark');e.style.left='calc(50% + '+Math.cos(a)*r+'px)';e.style.top='calc(46% + '+Math.sin(a)*r+'px)';e.style.animationDelay=(i*.23)+'s';if(i%3==0){e.style.background='#BDF4FF';e.style.boxShadow='0 0 10px 2px #5EE1F0'}}
})();</script>"""
AURA_HERO_LOGO_HTML = AURA_HERO_LOGO_HTML.replace("</style>", _AURA_FX_CSS + "</style>", 1).replace("</body>", _AURA_FX_JS + "</body>", 1)
AURA_BG_JS = '<script>\n(function(){\n  var P = window.parent; if (!P || P.__auraBgBoot) return; P.__auraBgBoot = true;\n  var D = P.document;\n  var code = "(" + function(){\n    if (window.__auraBg) return; window.__auraBg = true;\n    var c = document.createElement(\'canvas\'); c.id = \'aura-bg\';\n    c.style.cssText = \'position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:0;pointer-events:none;\';\n    document.body.appendChild(c);\n    var x = c.getContext(\'2d\'), W, H, DPR = Math.min(window.devicePixelRatio || 1, 2), pts = [], pulses = [], mouse = {x:-9999, y:-9999};\n    var still = window.matchMedia && window.matchMedia(\'(prefers-reduced-motion: reduce)\').matches;\n    function mk(){ return {x:Math.random()*W, y:Math.random()*H, vx:(Math.random()-.5)*.32, vy:(Math.random()-.5)*.32, r:Math.random()*1.3+.7, o:Math.random()<.13}; }\n    function size(){\n      W = window.innerWidth; H = window.innerHeight; c.width = W*DPR; c.height = H*DPR; x.setTransform(DPR,0,0,DPR,0,0);\n      var n = Math.max(34, Math.min(95, Math.round(W*H/21000)));\n      while (pts.length < n) pts.push(mk()); pts.length = n;\n    }\n    size(); window.addEventListener(\'resize\', size);\n    window.addEventListener(\'mousemove\', function(e){ mouse.x = e.clientX; mouse.y = e.clientY; });\n    window.addEventListener(\'mouseout\', function(){ mouse.x = -9999; mouse.y = -9999; });\n    var LINK = 135, MR = 170;\n    function frame(){\n      x.clearRect(0,0,W,H);\n      for (var i=0;i<pts.length;i++){\n        var p = pts[i];\n        if (!still){ p.x += p.vx; p.y += p.vy; if (p.x<-20) p.x=W+20; if (p.x>W+20) p.x=-20; if (p.y<-20) p.y=H+20; if (p.y>H+20) p.y=-20; }\n        var dm = Math.hypot(p.x-mouse.x, p.y-mouse.y);\n        if (dm < MR && dm > 1){ p.x += (mouse.x-p.x)*0.004; p.y += (mouse.y-p.y)*0.004; }\n        for (var j=i+1;j<pts.length;j++){\n          var q = pts[j], d = Math.hypot(p.x-q.x, p.y-q.y);\n          if (d < LINK){\n            var a = (1-d/LINK)*0.34;\n            x.strokeStyle = (p.o||q.o) ? \'rgba(255,138,61,\'+a+\')\' : \'rgba(110,168,255,\'+a+\')\';\n            x.lineWidth = 1; x.beginPath(); x.moveTo(p.x,p.y); x.lineTo(q.x,q.y); x.stroke();\n            if (!still && Math.random() < 0.0009 && pulses.length < 6) pulses.push({a:p, b:q, t:0});\n          }\n        }\n        if (dm < MR){\n          x.strokeStyle = \'rgba(255,138,61,\'+((1-dm/MR)*0.55)+\')\'; x.lineWidth = 1.1;\n          x.beginPath(); x.moveTo(p.x,p.y); x.lineTo(mouse.x,mouse.y); x.stroke();\n        }\n        x.fillStyle = p.o ? \'rgba(255,138,61,0.95)\' : \'rgba(150,190,255,0.75)\';\n        x.beginPath(); x.arc(p.x,p.y,p.r,0,6.2832); x.fill();\n      }\n      for (var k=pulses.length-1;k>=0;k--){\n        var u = pulses[k]; u.t += 0.025;\n        if (u.t >= 1){ pulses.splice(k,1); continue; }\n        var px = u.a.x + (u.b.x-u.a.x)*u.t, py = u.a.y + (u.b.y-u.a.y)*u.t;\n        x.fillStyle = \'rgba(94,225,240,0.95)\'; x.shadowColor = \'rgba(94,225,240,0.9)\'; x.shadowBlur = 10;\n        x.beginPath(); x.arc(px,py,2.2,0,6.2832); x.fill(); x.shadowBlur = 0;\n      }\n      if (!still && !document.hidden) window.requestAnimationFrame(frame); else if (still) {} else window.setTimeout(function(){ window.requestAnimationFrame(frame); }, 400);\n    }\n    frame();\n  }.toString() + ")();";\n  var s = D.createElement(\'script\'); s.id = \'aura-bg-script\'; s.textContent = code; D.head.appendChild(s);\n})();\n</script>'


def embed_html(markup: str, height: int) -> None:
    try:
        components.html(markup, height=height)
    except Exception:
        st.iframe(markup, height=height)


def render_ai_background() -> None:
    embed_html(AURA_BG_JS, 0)


def tab_nav(options: list, key: str, icons: list = None) -> str:
    """Persistent tab bar made of real buttons: the chosen tab survives every rerun
    (selectbox / slider / toggle changes) and the whole pill is one big tap target."""
    sk = f"{key}_sel"
    if st.session_state.get(sk) not in options:
        st.session_state[sk] = options[0]
    with st.container(key=key):
        cols = st.columns(len(options), gap="small")
        for i, (opt, col) in enumerate(zip(options, cols)):
            with col:
                is_on = st.session_state[sk] == opt
                if st.button(opt, key=f"{key}_b{i}", use_container_width=True,
                             type="primary" if is_on else "secondary",
                             icon=(icons[i] if icons else None)):
                    st.session_state[sk] = opt
                    st.rerun()
    return st.session_state[sk]


def section_head(icon: str, title: str, sub: str = "", accent: str = "#FF8A3D") -> None:
    sub_html = f'<div class="sh-s">{sub}</div>' if sub else ""
    html(f'''<div class="sh" style="--a:{accent};"><div class="sh-ic"><span class="material-symbols-outlined">{icon}</span></div>
<div><div class="sh-t">{title}</div>{sub_html}</div></div>''')


def html(markup: str) -> None:
    cleaned = "\n".join(line.strip() for line in markup.strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def run_inference_from_answers(answers: dict) -> None:
    student_frame = ENGINE.build_student_frame(answers, GAME_QUESTIONS)
    results = ENGINE.infer(student_frame)
    st.session_state.student_frame = student_frame
    st.session_state.profile = student_frame.slots["aptitude_signature"]
    st.session_state.results = results
    st.session_state.page = "result"

    if "run_history" not in st.session_state:
        st.session_state.run_history = []
    top_r = results[0]
    strand = student_frame.slots.get("shs_strand", "General")
    lic = student_frame.slots.get("licensure_pref", "Flexible")
    run_label = f"Session #{len(st.session_state.run_history) + 1} · {strand} ({top_r['frame'].get_slot('short_code')[0]} {top_r['match']:.1f}%)"
    snapshot = {
        "label": run_label,
        "strand": strand,
        "licensure_pref": lic,
        "dominant_strengths": ", ".join(student_frame.slots.get("dominant_strengths", [])),
        "top3": [
            {
                "name": r["frame"].name,
                "short": r["frame"].get_slot("short_code")[0],
                "match": r["match"],
                "cf": r["certainty_factor"],
                "licensure": r["frame"].get_slot("licensure_board")[0],
                "salary": r["frame"].get_slot("salary_bracket_php")[0],
            }
            for r in results[:3]
        ],
    }
    if (
        not st.session_state.run_history
        or st.session_state.run_history[-1]["top3"][0]["name"] != snapshot["top3"][0]["name"]
        or st.session_state.run_history[-1]["strand"] != snapshot["strand"]
    ):
        st.session_state.run_history.append(snapshot)


# =============================================================================
# 3. INTERACTIVE FRAME HIERARCHY GRAPH
# =============================================================================

def render_frame_hierarchy_graph() -> None:
    clusters = [
        {"id": "tech", "label": "Computing_&_Digital", "color": "#A78BFA", "info": "Cluster 1: Software, Data, IT Systems & Cybersecurity"},
        {"id": "eng", "label": "Engineering_&_Built", "color": "#FBBF24", "info": "Cluster 2: Civil, Mechanical, Electrical & Architecture (PRC Board)"},
        {"id": "biz", "label": "Business_&_Finance", "color": "#34D399", "info": "Cluster 3: Accounting, Management, Tourism & Hospitality"},
        {"id": "health", "label": "Health_&_Human_Svc", "color": "#F472B6", "info": "Cluster 4: Nursing, MedTech, Pharmacy, Psychology & Education"},
        {"id": "design", "label": "Creative_&_Spatial", "color": "#60A5FA", "info": "Cluster 5: Multimedia Arts, Interior Design & Industrial Design"},
    ]
    parent_map = {
        "cluster_tech": "tech", "cluster_eng": "eng", "cluster_biz": "biz",
        "cluster_health": "health", "cluster_design": "design",
    }
    courses = []
    for lf in KB.get_leaf_frames():
        pid = parent_map.get(lf.parent.frame_id, "tech")
        courses.append({
            "id": lf.frame_id,
            "parent": pid,
            "label": lf.get_slot("short_code")[0],
            "name": lf.name,
            "board": str(lf.get_slot("licensure_board")[0]),
            "pay": str(lf.get_slot("salary_bracket_php")[0]),
        })
    graph_json = json.dumps({"clusters": clusters, "courses": courses,
                             "root": {"label": "Academic_Program_Root",
                                      "info": "Root Frame: Default 4-Year Duration, OJT Required, CHED Curriculum (inherited by every cluster and course)"}})

    template = r"""
<!DOCTYPE html><html><head><meta charset="utf-8">
<style>
  *{box-sizing:border-box}
  html,body{margin:0;background:transparent;font-family:'Segoe UI',system-ui,sans-serif;color:#EAF0FB}
  #app{background:radial-gradient(circle at 50% 30%,#1A1442 0%,#0A0820 70%);border:1px solid rgba(255,255,255,.12);border-radius:18px;overflow:hidden}
  #top{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between;padding:14px 16px 4px}
  .hud{font-size:11.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;padding:8px 14px;border-radius:999px;background:rgba(10,8,32,.85);border:1px solid rgba(34,211,238,.45);color:#7DE3F4}
  .hud.b{border-color:rgba(167,139,250,.55);color:#C9B8FF}
  #legend{display:flex;flex-wrap:wrap;gap:10px;padding:10px 16px 0}
  .lg{display:inline-flex;align-items:center;gap:8px;padding:7px 13px;border-radius:999px;font-size:12px;font-weight:700;letter-spacing:.04em;color:#DCE4F5;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.16);cursor:pointer;user-select:none;transition:.15s}
  .lg i{width:10px;height:10px;border-radius:50%;background:var(--c);box-shadow:0 0 8px var(--c)}
  .lg:hover{background:rgba(255,255,255,.12)}
  .lg.on{background:color-mix(in srgb,var(--c) 22%,transparent);border-color:var(--c);color:#fff}
  canvas{display:block;width:100%;cursor:grab;touch-action:pan-y}
  canvas.drag{cursor:grabbing}
  #inspector{margin:0 14px 14px;padding:14px 18px;border-radius:14px;background:rgba(10,8,32,.92);border:1px solid rgba(167,139,250,.5);display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center}
  #nt{font-size:16px;font-weight:800;letter-spacing:.02em}
  #ntag{font-size:10.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;padding:4px 10px;border-radius:999px;border:1px solid var(--c,#22D3EE);color:var(--c,#22D3EE)}
  #nd{flex:1 1 280px;font-size:13.5px;line-height:1.55;color:#C7D2E8}
  .mini{font-size:12px;font-weight:700;padding:5px 11px;border-radius:999px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.16);color:#E6ECF8;margin-right:6px;display:inline-block;margin-top:4px}
</style></head><body>
<div id="app">
  <div id="top">
    <span class="hud">Frame Hierarchy Map &middot; drag to rotate &middot; hover any node</span>
    <span class="hud b">Root &rarr; 5 Field Clusters &rarr; __NCOURSES__ Courses</span>
  </div>
  <div id="legend"></div>
  <canvas id="c"></canvas>
  <div id="inspector">
    <span id="nt">Academic_Program_Root</span><span id="ntag" style="--c:#22D3EE">ROOT FRAME</span>
    <div id="nd">Hover over any node to see its inherited slots, board exam status, and salary range. Click a field above to focus on it.</div>
  </div>
</div>
<script>
const DATA = __DATA__;
const canvas = document.getElementById('c'), ctx = canvas.getContext('2d');
const DPR = Math.min(window.devicePixelRatio || 1, 2);
let W = 0, H = 0;
function fit(){
  W = document.getElementById('app').clientWidth; H = Math.max(430, Math.min(560, Math.round(W * 0.46)));
  canvas.width = W * DPR; canvas.height = H * DPR; canvas.style.height = H + 'px';
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  try { window.frameElement && (window.frameElement.style.height = (document.documentElement.scrollHeight + 4) + 'px'); } catch(e){}
}

/* ---- build nodes ---- */
const nodes = [], byId = {};
function add(n){ nodes.push(n); byId[n.id] = n; return n; }
add({id:'root', tier:0, label:DATA.root.label, color:'#22D3EE', info:DATA.root.info, tag:'Root Frame', parent:null, p:{x:0,y:-175,z:0}});
const N = DATA.clusters.length;
DATA.clusters.forEach((c, i) => {
  const a = (i / N) * Math.PI * 2 - Math.PI / 2;
  c.angle = a;
  add({id:c.id, tier:1, label:c.label, color:c.color, info:c.info, tag:'Field Cluster Frame', parent:'root',
       p:{x:Math.cos(a) * 150, y:-50, z:Math.sin(a) * 150}, cluster:c.id});
});
DATA.clusters.forEach(c => {
  const kids = DATA.courses.filter(x => x.parent === c.id);
  const sector = (Math.PI * 2 / N) * 0.84;
  kids.forEach((k, j) => {
    const t = kids.length === 1 ? 0 : (j / (kids.length - 1) - 0.5);
    const a = c.angle + t * sector;
    const r = 300 + (j % 2) * 34;
    add({id:k.id, tier:2, label:k.label, color:c.color, parent:c.id, cluster:c.id,
         name:k.name, board:k.board, pay:k.pay, tag:'Course Frame',
         info:'Inherits Root + ' + c.label.replace(/_/g,' ') + ' slots. Own slots: aptitude vector, careers, salary, subjects.',
         p:{x:Math.cos(a) * r, y:70 + (j % 2) * 22, z:Math.sin(a) * r}});
  });
});
const links = nodes.filter(n => n.parent).map(n => [n.parent, n.id]);

/* ---- legend / focus ---- */
let focus = null;
const lg = document.getElementById('legend');
DATA.clusters.forEach(c => {
  const el = document.createElement('span'); el.className = 'lg'; el.style.setProperty('--c', c.color);
  el.innerHTML = '<i></i>' + c.label.replace(/_/g, ' ');
  el.onclick = () => { focus = (focus === c.id) ? null : c.id; [...lg.children].forEach(x => x.classList.remove('on')); if (focus) el.classList.add('on'); };
  lg.appendChild(el);
});

/* ---- interaction ---- */
let rotY = 0.4, rotX = 0.3, dragging = false, lx = 0, ly = 0, mx = -999, my = -999, hovered = null, selected = null;
canvas.addEventListener('pointerdown', e => { dragging = true; lx = e.clientX; ly = e.clientY; canvas.classList.add('drag'); canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointerup', () => { dragging = false; canvas.classList.remove('drag'); });
canvas.addEventListener('pointerleave', () => { mx = my = -999; });
canvas.addEventListener('pointermove', e => {
  const r = canvas.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top;
  if (dragging){ rotY += (e.clientX - lx) * 0.008; rotX = Math.max(-0.2, Math.min(0.85, rotX + (e.clientY - ly) * 0.006)); lx = e.clientX; ly = e.clientY; }
});

function project(p){
  const cy = Math.cos(rotY), sy = Math.sin(rotY);
  const x1 = p.x * cy - p.z * sy, z1 = p.z * cy + p.x * sy;
  const cx = Math.cos(rotX), sx = Math.sin(rotX);
  const y2 = p.y * cx - z1 * sx, z2 = z1 * cx + p.y * sx;
  const fov = 760, sc = fov / (fov + z2 + 330);
  const S = Math.min(W / 820, H / 470);
  return {sx: W / 2 + x1 * sc * S, sy: H * 0.5 + y2 * sc * S, sc: sc * S, z: z2};
}

function inFocus(n){ return !focus || n.id === 'root' || n.cluster === focus; }
function lit(n){
  const h = hovered;
  if (!h) return true;
  if (n.id === h.id || n.id === 'root') return true;
  if (h.tier === 2) return n.id === h.parent;
  if (h.tier === 1) return n.parent === h.id || n.id === h.id;
  return true;
}

function drawLabel(text, x, y, font, color, bold){
  ctx.font = font; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const w = ctx.measureText(text).width + 14, h = parseInt(font.match(/(\d+)px/)[1]) + 9;
  ctx.fillStyle = 'rgba(8,6,28,.78)';
  ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x - w/2, y - h/2, w, h, 7) : ctx.rect(x - w/2, y - h/2, w, h); ctx.fill();
  ctx.fillStyle = color; ctx.fillText(text, x, y + 0.5);
  return {x: x - w/2, y: y - h/2, w, h};
}
function hit(a, b){ return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y; }

function draw(){
  if (!dragging && !hovered) rotY += 0.0028;
  ctx.clearRect(0, 0, W, H);
  const P = {}; nodes.forEach(n => P[n.id] = project(n.p));

  // ground rings for depth
  const root = P['root'];
  links.forEach(([a, b]) => {
    const A = P[a], B = P[b], nb = byId[b];
    const on = inFocus(nb) && lit(nb);
    ctx.globalAlpha = on ? (a === 'root' ? 0.7 : 0.5) : 0.07;
    const g = ctx.createLinearGradient(A.sx, A.sy, B.sx, B.sy);
    g.addColorStop(0, a === 'root' ? '#22D3EE' : byId[a].color); g.addColorStop(1, nb.color);
    ctx.strokeStyle = g; ctx.lineWidth = a === 'root' ? 2 : 1.2;
    ctx.beginPath(); ctx.moveTo(A.sx, A.sy); ctx.lineTo(B.sx, B.sy); ctx.stroke();
  });
  ctx.globalAlpha = 1;

  let hov = null;
  const order = [...nodes].sort((a, b) => P[b.id].z - P[a.id].z);   // far first
  order.forEach(n => {
    const p = P[n.id];
    const base = n.tier === 0 ? 17 : n.tier === 1 ? 11.5 : 7.5;
    const r = Math.max(4, base * p.sc);
    const on = inFocus(n) && lit(n);
    const depth = Math.max(0.55, Math.min(1, 1.15 - (p.z + 330) / 900));
    if (Math.hypot(mx - p.sx, my - p.sy) < r + 8 && on) hov = n;
    ctx.globalAlpha = on ? depth : 0.14;
    ctx.beginPath(); ctx.arc(p.sx, p.sy, r * 2.1, 0, 6.2832); ctx.fillStyle = n.color + '30'; ctx.fill();
    ctx.beginPath(); ctx.arc(p.sx, p.sy, r, 0, 6.2832); ctx.fillStyle = n.color; ctx.fill();
    if (n === hovered || n === selected){ ctx.lineWidth = 2.2; ctx.strokeStyle = '#fff'; ctx.stroke(); }
  });
  ctx.globalAlpha = 1;
  hovered = hov;
  if (hov) { selected = hov; }

  // labels: nearest first, skip any that would overlap an earlier label
  const placed = [];
  const lab = [...nodes].sort((a, b) => P[a.id].z - P[b.id].z);
  const tryLabel = (n, force) => {
    const p = P[n.id];
    const on = inFocus(n) && lit(n);
    if (!on && !force) return;
    const base = n.tier === 0 ? 17 : n.tier === 1 ? 11.5 : 7.5;
    const r = Math.max(4, base * p.sc);
    const font = n.tier === 0 ? '700 13px Segoe UI' : n.tier === 1 ? '700 12px Segoe UI' : '600 11px Segoe UI';
    ctx.font = font;
    const w = ctx.measureText(n.label).width + 14, h = parseInt(font.match(/(\d+)px/)[1]) + 9;
    const y = p.sy - r - h / 2 - 5;
    const box = {x: p.sx - w/2, y: y - h/2, w, h};
    if (!force && placed.some(q => hit(q, box))) return;
    placed.push(box);
    drawLabel(n.label, p.sx, y, font, force ? '#FFFFFF' : (n.tier === 2 ? '#DCE4F5' : '#FFFFFF'));
  };
  nodes.filter(n => n.tier <= 1).forEach(n => tryLabel(n, true));
  lab.filter(n => n.tier === 2).forEach(n => { if (n !== selected) tryLabel(n, false); });
  if (selected && selected.tier === 2) { const p = P[selected.id]; const r = Math.max(4, 7.5 * p.sc); drawLabel(selected.label, p.sx, p.sy - r - 15, '700 12px Segoe UI', '#22D3EE'); }

  if (selected){
    const t = document.getElementById('nt'), tg = document.getElementById('ntag'), d = document.getElementById('nd');
    const title = selected.tier === 2 ? selected.name : selected.label;
    if (t.textContent !== title){
      t.textContent = title; tg.textContent = selected.tag; tg.style.setProperty('--c', selected.color);
      if (selected.tier === 2){
        d.innerHTML = '<span class="mini">' + selected.label + '</span><span class="mini">' + selected.board + '</span><span class="mini">' + selected.pay + '</span><br>' + selected.info;
      } else d.textContent = selected.info;
    }
  }
  requestAnimationFrame(draw);
}
window.addEventListener('resize', fit);
fit(); draw(); setTimeout(fit, 250);
</script></body></html>
"""
    canvas_html = template.replace("__DATA__", graph_json).replace("__NCOURSES__", str(len(courses)))
    embed_html(canvas_html, 780)


# =============================================================================
# 4. TOP HEADER & FLOATING ADVISOR
# =============================================================================

def render_nav() -> None:
    c_brand, c_nav = st.columns([5.8, 2.2])
    with c_brand:
        html("""
        <div class="aura-nick" title="AURA Intelligent Expert System">
          <div class="aura-blob">
            <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
              <g class="orbit"><circle cx="20" cy="20" r="16" stroke="#18181B" stroke-width="1.6" stroke-dasharray="3 4" opacity="0.55"/></g>
              <path d="M20 20L9 9M20 20L31 9M20 20L9 31M20 20L31 31" stroke="#18181B" stroke-width="2" stroke-linecap="round"/>
              <circle class="node" cx="9" cy="9" r="3.2" fill="#FEF08A" stroke="#18181B" stroke-width="1.6"/>
              <circle class="node" cx="31" cy="9" r="3.2" fill="#FFFFFF" stroke="#18181B" stroke-width="1.6"/>
              <circle class="node" cx="9" cy="31" r="3.2" fill="#FFFFFF" stroke="#18181B" stroke-width="1.6"/>
              <circle class="node" cx="31" cy="31" r="3.2" fill="#FEF08A" stroke="#18181B" stroke-width="1.6"/>
              <circle cx="20" cy="20" r="6" fill="#FFFFFF" stroke="#18181B" stroke-width="2.2"/>
              <circle cx="20" cy="20" r="2.2" fill="#18181B"/>
            </svg>
          </div>
          <div>
            <div class="aura-wordmark"><span class="aura-letter">A</span><span class="aura-letter">U</span><span class="aura-letter">R</span><span class="aura-letter">A</span></div>
            <div class="aura-sys-row">
              <span class="aura-sys-chip"><i></i>INTELLIGENT SYSTEM · ONLINE<b>_</b></span>
              <span class="aura-sys-title">COURSE &amp; CAREER ADVISOR</span>
            </div>
          </div>
        </div>
        """)
    with c_nav:
        if st.session_state.page != "home":
            if st.button("BACK TO HOME", key="nav_restart", use_container_width=True, type="secondary", icon=":material/home:"):
                reset_assessment("home")
                st.rerun()
        else:
            if st.button("SIMULAN ANG MATCH", key="nav_start", use_container_width=True, type="primary", icon=":material/rocket_launch:"):
                reset_assessment("quiz")
                st.rerun()
    html('<hr style="border:none;border-top:2px solid rgba(255,255,255,0.12);margin:14px 0 20px;opacity:0.15;"/>')


CHAT_STARTERS = [
    ("payments", "Magkano ang sweldo ng Nurse?"),
    ("terminal", "Anong course kung mahilig ako sa tech?"),
    ("verified", "Ano ang PRC board exam?"),
    ("school", "May scholarships ba sa college?"),
]


def _chat_submit(q: str, typing_slot) -> None:
    st.session_state.chat_history.append({"role": "user", "text": q})
    typing_slot.markdown("""
    <div class="aura-typing-box"><div class="aura-dots"><span></span><span></span><span></span></div><span>AURA IS THINKING...</span></div>
    """, unsafe_allow_html=True)
    resp = answer_chatbot_smart(q)
    typing_slot.empty()
    st.session_state.chat_history.append({"role": "bot", **resp})


def render_floating_advisor() -> None:
    with st.popover("ASK ADVISOR", icon=":material/smart_toy:"):
        html("""
        <div class="chat-hero">
          <div class="aura-ai-core"><div class="aura-blob sm">
            <svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
              <g class="orbit"><circle cx="20" cy="20" r="16" stroke="#18181B" stroke-width="1.6" stroke-dasharray="3 4" opacity="0.55"/></g>
              <path d="M20 20L9 9M20 20L31 9M20 20L9 31M20 20L31 31" stroke="#18181B" stroke-width="2" stroke-linecap="round"/>
              <circle class="node" cx="9" cy="9" r="3.2" fill="#FEF08A" stroke="#18181B" stroke-width="1.6"/>
              <circle class="node" cx="31" cy="9" r="3.2" fill="#FFFFFF" stroke="#18181B" stroke-width="1.6"/>
              <circle class="node" cx="9" cy="31" r="3.2" fill="#FFFFFF" stroke="#18181B" stroke-width="1.6"/>
              <circle class="node" cx="31" cy="31" r="3.2" fill="#FEF08A" stroke="#18181B" stroke-width="1.6"/>
              <circle cx="20" cy="20" r="6" fill="#FFFFFF" stroke="#18181B" stroke-width="2.2"/>
              <circle cx="20" cy="20" r="2.2" fill="#18181B"/>
            </svg></div></div>
          <div><div class="nm">AURA AI Assistant</div><div class="st"><i></i>ONLINE · ASK ANYTHING</div></div>
        </div>
        """)

        hist = st.session_state.chat_history
        typing_slot = st.empty()

        if len(hist) <= 1:
            html("""
            <div class="chat-welcome">
              <h4>Kumusta! Ako si <em>AURA</em>.</h4>
              <p>Tanungin mo ako tungkol sa college courses, sweldo, PRC board exams, scholarships, o kung anong career ang bagay sa'yo.</p>
            </div>
            <div class="chat-sec">Subukan mong itanong</div>
            """)
            with st.container(key="chat_starters"):
                sc = st.columns(2, gap="small")
                for i, (ic, q) in enumerate(CHAT_STARTERS):
                    with sc[i % 2]:
                        if st.button(q, key=f"chat_starter_{i}", use_container_width=True, icon=f":material/{ic}:"):
                            _chat_submit(q, typing_slot)
                            st.rerun()
        else:
            for msg in hist[-6:]:
                if msg["role"] == "user":
                    html(f'<div class="chat-bubble-user">{_e(msg["text"])}</div>')
                else:
                    with st.container(border=True):
                        eng = msg.get("engine", "")
                        html(f'<div class="bot-hd"><span class="av"></span>AURA<span class="en">{_e(eng)}</span></div>')
                        st.markdown(msg["text"])

        with st.form("advisor_form", clear_on_submit=True):
            c_in, c_btn = st.columns([3.4, 1.4])
            with c_in:
                user_q = st.text_input("Ask", placeholder="Magtanong ng kahit ano...", label_visibility="collapsed")
            with c_btn:
                sent = st.form_submit_button("SEND", use_container_width=True, icon=":material/send:")
            if sent and user_q.strip():
                _chat_submit(user_q.strip(), typing_slot)
                st.rerun()


# =============================================================================
# 5. PAGE 1: ORGANIZED HOME (CLEAN HERO + TOP-LEVEL TABS)
# =============================================================================

def render_home() -> None:
    hero_left, hero_right = st.columns([1.2, 1.0], gap="large")

    with hero_left:
        html(f"""
<div style="padding:6px 2px 0;">
  <div class="aura-brand-pill"><i class="dot"></i><span>AI COURSE MATCH · PHILIPPINES</span></div>
  <h1 class="hero-title">Anong course ang <span class="grad">talagang bagay sa'yo?</span></h1>
  <p class="hero-sub">Sagutin ang 10 tanong. Makikita mo agad ang top matches mo, kasama ang starting pay, board exam, at kung bakit sila swak sa'yo.</p>
  <div class="hs-grid">
    <div class="hs-card" style="--hc:#FF8A3D;">
      <div class="hs-ic"><span class="material-symbols-outlined">school</span></div>
      <div><div class="hs-n">{KB_STATS['leaf_frames']}</div><div class="hs-l">CHED Courses</div></div>
    </div>
    <div class="hs-card" style="--hc:#5EE1F0;">
      <div class="hs-ic"><span class="material-symbols-outlined">timer</span></div>
      <div><div class="hs-n">2</div><div class="hs-l">Minuto Lang</div></div>
    </div>
    <div class="hs-card" style="--hc:#5EE0A0;">
      <div class="hs-ic"><span class="material-symbols-outlined">redeem</span></div>
      <div><div class="hs-n">100%</div><div class="hs-l">Libre</div></div>
    </div>
  </div>
</div>
""")
        b1, b2 = st.columns([1.35, 1.0])
        with b1:
            if st.button("SIMULAN ANG MATCH", use_container_width=True, key="start_btn", type="primary", icon=":material/rocket_launch:"):
                reset_assessment("quiz")
                st.rerun()
        with b2:
            if st.button("TRY SAMPLE STUDENT", use_container_width=True, key="hero_demo_btn", type="secondary", icon=":material/science:"):
                sample = QUICK_TRY_PROFILES["STEM / ICT · Software & AI"]
                st.session_state.answers = dict(sample)
                run_inference_from_answers(sample)
                st.rerun()

    with hero_right:
        embed_html(AURA_HERO_LOGO_HTML, 380)

    html("""
<div class="grid-3">
  <div class="step-box" style="--sc:#FF8A3D;"><div class="step-ic"><span class="material-symbols-outlined">edit_note</span></div><div class="step-num">01 · SAGUTIN</div><div class="step-ttl">10 quick na tanong</div><div class="step-txt">Strand, hilig, at kung saan mo nakikita sarili mo.</div></div>
  <div class="step-box" style="--sc:#5EE1F0;"><div class="step-ic"><span class="material-symbols-outlined">monitoring</span></div><div class="step-num">02 · PANOORIN</div><div class="step-ttl">Live na top matches</div><div class="step-txt">Nag-a-update ang ranking sa bawat sagot mo.</div></div>
  <div class="step-box" style="--sc:#5EE0A0;"><div class="step-ic"><span class="material-symbols-outlined">task_alt</span></div><div class="step-num">03 · PILIIN</div><div class="step-ttl">Sweldo, board exam, roadmap</div><div class="step-txt">May career persona ka pa na ma-u-unlock.</div></div>
</div>
""")

    html('<div style="height:22px;"></div>')

    T_DEMO = "Sample Students"
    T_COURSES = f"Lahat ng {KB_STATS['leaf_frames']} Courses"
    T_ARCH = "Expert System (Panel View)"
    home_tab = tab_nav([T_DEMO, T_COURSES, T_ARCH], "tabnav_home",
                       [":material/groups:", ":material/menu_book:", ":material/account_tree:"])

    if home_tab == T_DEMO:
        section_head("groups", "Pumili ng Sample Student", "I-tap ang isang profile para makita agad ang buong resulta niya.", "#FF8A3D")
        p_items = list(QUICK_TRY_PROFILES.items())
        for row_i in range(0, len(p_items), 3):
            pcols = st.columns(3)
            for col_i in range(3):
                if row_i + col_i >= len(p_items):
                    break
                label, preset_ans = p_items[row_i + col_i]
                with pcols[col_i]:
                    if st.button(label, key=f"preset_{row_i}_{col_i}", use_container_width=True, type="secondary", icon=":material/person:"):
                        st.session_state.answers = dict(preset_ans)
                        run_inference_from_answers(preset_ans)
                        st.rerun()

    if home_tab == T_COURSES:
        f_col1, f_col2, f_col3 = st.columns([1.1, 1.2, 1.1])
        with f_col1:
            strand_options = ["All SHS Strands", "STEM", "ABM", "HUMSS", "TVL-ICT", "TVL-IA/HE", "Arts & Design", "GAS"]
            selected_strand = st.selectbox("Filter by SHS Strand:", strand_options, key="home_strand_filter")
        with f_col2:
            cluster_options = ["All Fields"] + sorted({lf.get_slot("cluster")[0] for lf in KB.get_leaf_frames()})
            selected_cluster = st.selectbox("Filter by Field:", cluster_options, key="home_cluster_filter")
        with f_col3:
            board_filter = st.selectbox("Filter by Board Exam:", ["All Courses", "PRC Board Exam Required", "No Board Exam (Skills / Portfolio)"], key="home_board_filter")

        leaf_frames = []
        for lf in KB.get_leaf_frames():
            cl_val, _ = lf.get_slot("cluster")
            lic_val, _ = lf.get_slot("licensure_board")
            strands_val, _ = lf.get_slot("recommended_strands")
            if selected_strand != "All SHS Strands" and selected_strand not in strands_val:
                continue
            if selected_cluster != "All Fields" and cl_val != selected_cluster:
                continue
            if board_filter == "PRC Board Exam Required" and "Non-Board" in str(lic_val):
                continue
            if board_filter == "No Board Exam (Skills / Portfolio)" and "Non-Board" not in str(lic_val):
                continue
            leaf_frames.append(lf)

        st.caption(f"{len(leaf_frames)} sa {KB_STATS['leaf_frames']} courses")
        for row_start in range(0, len(leaf_frames), 3):
            cols = st.columns(3)
            for col_idx in range(3):
                if row_start + col_idx >= len(leaf_frames):
                    break
                lf = leaf_frames[row_start + col_idx]
                short, _ = lf.get_slot("short_code")
                cluster, _ = lf.get_slot("cluster")
                blurb, _ = lf.get_slot("blurb")
                salary, _ = lf.get_slot("salary_bracket_php")
                licensure, _ = lf.get_slot("licensure_board")
                banner_uri, _ = lf.get_slot("banner_uri")
                photo_url, _ = lf.get_slot("photo_url")
                careers, _ = lf.get_slot("career_roles")
                c1, c2 = lf.get_slot("accent_colors")[0]
                icon_svg = get_3d_icon_svg(lf.frame_id, 34, c1, c2)

                with cols[col_idx]:
                    strands_txt = " · ".join(lf.get_slot("recommended_strands")[0])
                    html(f"""
<div class="course-card">
  {course_scene_svg(lf.frame_id, c1, c2, short, "home")}
  <div class="course-body">
    <div class="course-header">
      <div class="icon-wrap">{icon_svg}</div>
      <div>
        <div class="course-title">{lf.name}</div>
        <div class="course-cluster">{cluster}</div>
      </div>
    </div>
    <p class="course-desc">{blurb}</p>
    <div class="course-meta-row">
      <span class="course-pill sal">{salary}</span>
      <span class="course-pill lic">{licensure}</span>
    </div>
    <div class="course-foot">BEST FOR · {strands_txt}</div>
  </div>
</div>
""")

    if home_tab == T_ARCH:
        section_head("account_tree", "Frame Inheritance Inspector", "Technical Knowledge-Base view para sa Intelligent Systems panel.", "#8B5CF6")
        all_frame_labels = {f"{f.name} ({'Course Frame' if f.is_leaf else 'Parent / Root Frame'})": f.frame_id for f in KB.frames.values()}
        chosen_label = st.selectbox("Inspect Frame Inheritance Path:", list(all_frame_labels.keys()), key="kb_inspector_select")
        inspected_f = KB.frames[all_frame_labels[chosen_label]]
        chain = inspected_f.get_inheritance_chain()
        chain_html = " <span style='font-weight:800;color:#6EA8FF;font-size:16px;'>-></span> ".join(
            f'<span class="node-pill {"leaf" if idx == len(chain)-1 else ""}">{node}</span>'
            for idx, node in enumerate(chain)
        )
        html(f"""
        <div class="panel" style="margin-bottom:14px;">
          <div style="font-family:'Sora';font-weight:800;font-size:15.5px;color:#6EA8FF;">
            Inheritance Path for <code>{inspected_f.name}</code>
          </div>
          <div class="chain-box">{chain_html}</div>
        </div>
        """)
        resolved = inspected_f.resolve_all_slots()
        rows = []
        for s_name, s_info in resolved.items():
            if s_name in ("banner_uri", "photo_url", "accent_colors", "emoji"):
                continue
            val = s_info["value"]
            if isinstance(val, dict):
                val = ", ".join(f"{k}:{v}" for k, v in val.items())
            elif isinstance(val, list):
                val = ", ".join(str(x) for x in val)
            rows.append({
                "Slot Name": s_name,
                "Value": str(val),
                "Came From Frame": s_info["source"],
                "Status": s_info["status"],
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)
        render_frame_hierarchy_graph()


# =============================================================================
# 6. PAGE 2: 10-QUESTION ASSESSMENT (CLEAN 2-COLUMN WORKSPACE)
# =============================================================================

PLAYFUL_STEP_VIBES = [
    ("ROUND 1 · ORIGIN STORY", "Anong SHS strand ang pinili mo (o pinakamalapit sa'yo)?"),
    ("ROUND 2 · WEEKEND ENERGY", "Kapag walang pasok, anong ginagawa mo nang hindi ka napapagod?"),
    ("ROUND 3 · MATH VIBE CHECK", "Gaano ka ka-chill kapag may numbers, formulas, o logic puzzles?"),
    ("ROUND 4 · BRAIN MODE", "Paano ka mag-solve kapag may mabigat na group project o problem?"),
    ("ROUND 5 · DREAM TOOLKIT", "Aling gear o workspace ang pinaka-nakaka-excite hawakan?"),
    ("ROUND 6 · IDEAL WORKPLACE", "Saan mo nakikita ang sarili mo 5 years from now?"),
    ("ROUND 7 · BARKADA ROLE", "Sa group thesis o capstone, ikaw yung laging..."),
    ("ROUND 8 · BOARD EXAM TAKE", "Gusto mo ba ng PRC licensure exam o portfolio-first career?"),
    ("ROUND 9 · COLLEGE TIMELINE", "Ilang taon ka handang mag-grind bago sumabak sa work?"),
    ("ROUND 10 · MAIN CHARACTER GOAL", "Anong legacy o impact ang gusto mong iwan sa career mo?"),
]

PASTEL_CARD_TINTS = ["#FEF9C3", "#FCE7F3", "#DBEAFE", "#DCFCE7", "#EDE9FE", "#FFEDD5", "#E0F2FE"]


def render_quiz() -> None:
    total = len(CONSULTATION_QUESTIONS)
    step = st.session_state.qstep
    q = CONSULTATION_QUESTIONS[step]
    answered_count = len(st.session_state.answers)

    answered_qs = [CONSULTATION_QUESTIONS[i] for i in range(total) if CONSULTATION_QUESTIONS[i]["id"] in st.session_state.answers]
    live_sf = ENGINE.build_student_frame(st.session_state.answers, answered_qs)
    live_res = ENGINE.infer(live_sf) if answered_count > 0 else []

    vibe_tag, playful_sub = PLAYFUL_STEP_VIBES[step % len(PLAYFUL_STEP_VIBES)]
    prog_pct = int(((step + 1) / total) * 100)

    html(f"""
    <div class="panel" style="padding:12px 18px;margin-bottom:12px;">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
        <span style="font-family:'JetBrains Mono',monospace;font-weight:700;font-size:12px;letter-spacing:0.07em;color:var(--brand-2);">
          {vibe_tag}
        </span>
        <span style="font-family:'JetBrains Mono',monospace;font-size:11.5px;font-weight:700;color:var(--tx3);">{answered_count}/{total} SAGOT</span>
      </div>
      <div class="meter" style="margin-top:8px;height:10px;"><span style="width:{prog_pct}%;"></span></div>
    </div>
    """)

    step_cols = st.columns(total)
    for s_i in range(total):
        q_item = CONSULTATION_QUESTIONS[s_i]
        is_curr = (s_i == step)
        is_done = (q_item["id"] in st.session_state.answers)
        pill_txt = f"✓ {s_i+1}" if (is_done and not is_curr) else f"Q{s_i+1}"
        with step_cols[s_i]:
            if st.button(
                pill_txt,
                key=f"step_nav_{s_i}",
                use_container_width=True,
                type="primary" if is_curr else "secondary",
            ):
                st.session_state.qstep = s_i
                st.rerun()

    col_q, col_wm = st.columns([1.55, 1.0], gap="large")

    with col_q:
        html(f"""
        <div class="panel" style="padding:16px 20px;margin-bottom:12px;">
          <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-bottom:8px;">
            <span class="aura-tag-pill">{q['badge']}</span>
          </div>
          <h3 style="font-size:19px;line-height:1.35;margin:4px 0 6px;">{q['text']}</h3>
          <p class="small-muted" style="font-size:13px;margin:0;line-height:1.5;">{q['rationale']}</p>
        </div>
        """)

        current_choice_idx = st.session_state.answers.get(q["id"])
        choices = q["choices"]

        for row_start in range(0, len(choices), 2):
            row_cols = st.columns(2, gap="medium")
            for col_offset in range(2):
                idx = row_start + col_offset
                if idx >= len(choices):
                    break
                ch = choices[idx]
                vis = get_choice_card_visuals(q["id"], idx, ch)
                is_selected = (current_choice_idx == idx)
                acc = vis["accent"]
                status_chip = (
                    "<span class='opt-pick'>YOUR PICK</span>"
                    if is_selected else
                    ""
                )

                with row_cols[col_offset]:
                    with st.container(border=True, key=f"qopt_{step}_{idx}"):
                        html(f"""
                        <div style="--a:{acc};" class="opt{' sel' if is_selected else ''}">
                          <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;">
                            <div class="opt-ic"><span class="material-symbols-outlined" style="font-size:18px;color:{acc};">{vis['g_icon']}</span></div>
                            {status_chip}
                          </div>
                          <div class="opt-ttl">{vis['title']}</div>
                          <div class="opt-sub">{vis['subtitle']}</div>
                        </div>
                        """)
                        action_label = "✓ Napili" if is_selected else "Piliin ->"
                        if st.button(
                            action_label,
                            key=f"opt_{step}_{idx}",
                            use_container_width=True,
                            type="primary" if is_selected else "secondary",
                        ):
                            st.session_state.answers[q["id"]] = idx
                            if step < total - 1:
                                st.session_state.qstep += 1
                                st.rerun()
                            else:
                                run_inference_from_answers(st.session_state.answers)
                                st.rerun()

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        nav_c1, nav_c2, nav_c3 = st.columns([1, 1, 1.35])
        with nav_c1:
            if step > 0:
                if st.button("<- Previous", key="prev_stage_btn", use_container_width=True, type="secondary"):
                    st.session_state.qstep -= 1
                    st.rerun()
        with nav_c2:
            if step < total - 1 and q["id"] in st.session_state.answers:
                if st.button("Next ->", key="next_stage_btn", use_container_width=True, type="secondary"):
                    st.session_state.qstep += 1
                    st.rerun()
        with nav_c3:
            if len(st.session_state.answers) >= 3:
                if st.button("Ipakita Results Ko ->", key="early_eval_btn", use_container_width=True, type="primary"):
                    run_inference_from_answers(st.session_state.answers)
                    st.rerun()

    with col_wm:
        asserted_items = {
            k: v for k, v in live_sf.slots.items()
            if k not in ("aptitude_signature", "dominant_strengths", "answered_stages")
        }
        fact_count = len(asserted_items)
        wm_rows_html = ""
        if asserted_items:
            for sk, sv in asserted_items.items():
                pretty_k = SLOT_FRIENDLY_NAMES.get(sk, sk)
                wm_rows_html += (
                    f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:12.5px;padding:8px 11px;'
                    f'margin-bottom:6px;border-radius:10px;background:rgba(255,255,255,0.045);border:1px solid rgba(255,255,255,0.12);">'
                    f'<span style="color:#8793AB;font-weight:600;">{pretty_k}</span>'
                    f'<span style="color:#EAF0FB;font-weight:800;text-align:right;">{sv}</span></div>'
                )
        else:
            wm_rows_html = (
                '<div style="padding:12px 14px;border-radius:12px;background:rgba(110,168,255,0.12);'
                'border:1.5px solid rgba(255,255,255,0.12);display:flex;align-items:flex-start;gap:10px;">'
                '<span class="material-symbols-outlined" style="font-size:20px;color:#6EA8FF;margin-top:1px;">touch_app</span>'
                '<div style="font-size:12.5px;color:#B4BFD3;line-height:1.45;">'
                '<strong style="color:#EAF0FB;">Your Profile is Ready!</strong><br/>'
                'Click any card on the left to watch your live course matches appear here.'
                '</div></div>'
            )

        # Live Top 3 Strengths Pill Strip (Interactive Feedback!)
        strengths_strip_html = ""
        if answered_count > 0:
            dom_s = live_sf.slots.get("dominant_strengths", [])
            if dom_s:
                pills = "".join(
                    f'<span style="font-size:11px;font-weight:700;padding:4px 9px;border-radius:999px;background:rgba(110,168,255,0.12);border:1px solid rgba(255,255,255,0.12);color:#8FB8FF;">{s.split(" (")[0]}</span>'
                    for s in dom_s
                )
                strengths_strip_html = f'<div style="margin-top:8px;"><div style="font-size:11px;font-weight:800;color:#8793AB;margin-bottom:5px;">TOP DETECTED STRENGTHS:</div><div style="display:flex;flex-wrap:wrap;gap:6px;">{pills}</div></div>'

        if answered_count == 0:
            top4_html = """
            <div style="margin-top:8px;padding:16px 14px;border-radius:12px;background:rgba(255,255,255,0.045);border:1.5px solid rgba(255,255,255,0.12);">
              <div style="display:flex;align-items:center;justify-content:space-between;">
                <div style="display:flex;align-items:center;gap:8px;">
                  <span class="material-symbols-outlined" style="font-size:20px;color:#6EA8FF;">monitoring</span>
                  <span style="font-family:'Sora';font-size:20px;font-weight:800;color:#EAF0FB;">0.0% <span style="font-size:13px;font-weight:600;color:#8793AB;">Match</span></span>
                </div>
                <span style="font-size:10.5px;font-weight:800;padding:3px 9px;border-radius:999px;background:rgba(110,168,255,0.12);color:#6EA8FF;border:1px solid rgba(255,255,255,0.12);">READY</span>
              </div>
              <div style="font-size:12.5px;color:#B4BFD3;line-height:1.45;margin-top:8px;">
                Your Top 4 course recommendations will calculate live as soon as you pick an answer.
              </div>
              <div class="meter standby" style="height:8px;margin-top:12px;"><span></span></div>
            </div>
            """
        else:
            lead_cluster, _ = live_res[0]["frame"].get_slot("cluster")
            lead_persona = get_career_persona(lead_cluster)
            top4_html = f"""
            <div style="margin:8px 0 10px;padding:11px 13px;border-radius:12px;background:rgba(255,255,255,0.05);border:1px solid var(--line);border-left:3px solid {lead_persona['accent']};">
              <div style="display:flex;align-items:center;gap:7px;">
                <span class="material-symbols-outlined" style="font-size:18px;color:{lead_persona['accent']};">{lead_persona['icon']}</span>
                <span style="font-family:'JetBrains Mono',monospace;font-size:10px;font-weight:700;letter-spacing:0.08em;color:#8793AB;text-transform:uppercase;">LIVE CAREER PERSONA</span>
              </div>
              <div style="font-family:'Sora';font-size:15px;font-weight:800;color:#FFFFFF;margin-top:2px;">{lead_persona['title']}</div>
              <div style="font-size:11.5px;color:#8793AB;">{lead_persona['vibe']}</div>
            </div>
            """
            rank_colors = ["#2563EB", "#7C3AED", "#059669", "#EA580C"]
            for rank_i, r in enumerate(live_res[:4], 1):
                rf = r["frame"]
                rshort, _ = rf.get_slot("short_code")
                rc1, rc2 = rf.get_slot("accent_colors")[0]
                rsal, _ = rf.get_slot("salary_bracket_php")
                rc = rank_colors[(rank_i - 1) % len(rank_colors)]
                rthumb = course_scene_svg(rf.frame_id, rc1, rc2, rshort, f"q{rank_i}", css_class="", show_label=False,
                                          style=f"width:48px;height:48px;border-radius:10px;border:2px solid {rc};flex-shrink:0;", square=True)
                top4_html += f"""
                <div style="margin-top:10px;padding:10px 12px;border-radius:12px;background:rgba(255,255,255,0.045);border:1.5px solid rgba(255,255,255,0.12);">
                  <div style="display:flex;align-items:center;gap:10px;">
                    {rthumb}
                    <div style="flex:1;min-width:0;">
                      <div style="display:flex;justify-content:space-between;align-items:baseline;gap:6px;font-size:13px;font-weight:800;">
                        <span style="color:#EAF0FB;"><span style="color:{rc};">#{rank_i}</span> {rf.name} <span style="color:#8793AB;">({rshort})</span></span>
                        <span style="color:{rc};white-space:nowrap;">{r['match']:.1f}%</span>
                      </div>
                      <div style="font-size:11px;font-weight:700;color:#8793AB;margin-top:2px;">Starting Pay: {rsal}</div>
                    </div>
                  </div>
                  <div class="meter rank-{rank_i}" style="height:8px;margin-top:8px;"><span style="width:{r['match']:.0f}%;"></span></div>
                </div>
                """

        html(f"""
        <div style="background:rgba(255,255,255,0.045);border:1.5px solid rgba(255,255,255,0.12);border-top:2px solid #FF6B00;border-radius:16px;padding:18px;box-shadow:0 6px 18px rgba(15,23,42,0.05);">
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;">
            <div style="display:flex;align-items:center;gap:7px;">
              <span class="material-symbols-outlined" style="font-size:19px;color:#6EA8FF;">person_check</span>
              <span style="font-family:'Sora';font-weight:800;font-size:13.5px;letter-spacing:0.04em;color:#EAF0FB;">YOUR LIVE PROFILE</span>
            </div>
            <span style="font-size:11px;font-weight:800;padding:3px 9px;border-radius:6px;white-space:nowrap;background:rgba(110,168,255,0.12);color:#6EA8FF;">{fact_count} / {total}</span>
          </div>
          <div style="margin-bottom:10px;">{wm_rows_html}{strengths_strip_html}</div>
          <hr style="border:none;border-top:1.5px solid rgba(255,255,255,0.12);margin:14px 0;"/>
          <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:4px;">
            <div style="display:flex;align-items:center;gap:7px;">
              <span class="material-symbols-outlined" style="font-size:19px;color:#6EA8FF;">leaderboard</span>
              <span style="font-family:'Sora';font-weight:800;font-size:13.5px;letter-spacing:0.04em;color:#EAF0FB;">LIVE TOP 4 COURSES</span>
            </div>
            <span style="font-size:11px;font-weight:800;color:#5EE0A0;">{"LIVE" if answered_count > 0 else "WAITING"}</span>
          </div>
          <div style="font-size:12.5px;color:#8793AB;margin-bottom:6px;">
            {"Updates automatically with every answer:" if answered_count > 0 else "Select an option on the left to begin:"}
          </div>
          {top4_html}
        </div>
        """)


# =============================================================================
# 7. PAGE 3: ORGANIZED RESULTS & EXPLANATION (TABBED SO NOTHING FEELS CLUTTERED)
# =============================================================================

# =============================================================================
# 7A. RESULT PAGE HELPERS: "BAKIT #1" STORY CARD + 8 SKILL CARDS
# =============================================================================

REASON_ICONS = [
    ("strand", "school"), ("interest", "favorite"), ("quantitative", "calculate"), ("math", "calculate"),
    ("tool", "build"), ("environment", "domain"), ("workplace", "domain"), ("licens", "verified"),
    ("board", "verified"), ("duration", "schedule"), ("vision", "flag"), ("career", "flag"),
    ("team", "groups"), ("role", "groups"), ("problem", "psychology"), ("style", "psychology"),
]


def _reason_icon(title: str) -> str:
    t = title.lower()
    for key, icon in REASON_ICONS:
        if key in t:
            return icon
    return "check_circle"


def _e(x) -> str:
    return _html.escape(str(x), quote=False)


def build_reason_cards(trace: list) -> str:
    cards = ""
    for raw in (trace or [])[:4]:
        bonus, body = "", raw
        m = re.match(r"^\[(.*?)\]\s*(.*)$", raw)
        if m:
            hdr, body = m.group(1), m.group(2)
            b = re.search(r"([+-]\d+(?:\.\d+)?%)", hdr)
            bonus = b.group(1) if b else ""
        title, sep, rest = body.partition(": ")
        if not sep:
            title, rest = "Strong Match", body
        bonus_html = f'<span class="why-bonus">{_e(bonus)} MATCH</span>' if bonus else ""
        cards += (
            f'<div class="why-reason"><div class="ic"><span class="material-symbols-outlined">{_reason_icon(title)}</span></div>'
            f'<div><div class="rt">{_e(title)}{bonus_html}</div><div class="rb">{_e(rest)}</div></div></div>'
        )
    if not cards:
        cards = ('<div class="why-reason"><div class="ic"><span class="material-symbols-outlined">check_circle</span></div>'
                 '<div><div class="rt">Strong Match</div><div class="rb">Tugma ito sa pinakamataas mong skill at interest scores.</div></div></div>')
    return cards


def render_why_card(top: dict, f, c1: str, c2: str) -> None:
    short, _ = f.get_slot("short_code")
    tagline, _ = f.get_slot("tagline")
    blurb, _ = f.get_slot("blurb")
    careers, _ = f.get_slot("career_roles")
    subjects, _ = f.get_slot("core_subjects")
    salary, _ = f.get_slot("salary_bracket_php")
    outlook, _ = f.get_slot("industry_outlook")
    licensure, _ = f.get_slot("licensure_board")
    tools, _ = f.get_slot("core_tools")
    tuition, _ = f.get_slot("tuition_tier")
    duration, _ = f.get_slot("degree_duration")

    scene = course_scene_svg(f.frame_id, c1, c2, short, "why", css_class="", show_label=False)
    careers_html = "".join(f'<span class="why-chip"><span class="material-symbols-outlined">work</span>{_e(c)}</span>' for c in careers[:6])
    subj_html = "".join(f'<span class="why-subj"><i>{n:02d}</i>{_e(x)}</span>' for n, x in enumerate(subjects[:8], 1))
    pct = max(0, min(100, top["match"]))

    tiles = [
        ("payments", "#5EE0A0", "Starting Pay", salary),
        ("verified", "#6EA8FF", "Board Exam", licensure),
        ("build", "#FBBF24", "Tools na Gagamitin", tools),
        ("account_balance_wallet", "#F472B6", "Tuition", tuition),
        ("schedule", "#5EE1F0", "Haba ng Course", duration),
    ]
    tiles_html = "".join(
        f'<div class="why-tile" style="--tc:{c};"><div class="th"><span class="material-symbols-outlined">{ic}</span>{lbl}</div>'
        f'<div class="tv">{_e(val)}</div></div>'
        for ic, c, lbl, val in tiles if val
    )

    html(f"""
<div class="why-card">
  <div class="why-scene">
    {scene}
    <div class="why-cap">
      <div class="why-eyebrow">BAKIT ITO ANG #1 MO</div>
      <h3 class="why-title">Bakit <em>{_e(short)}</em> ang swak sa'yo?</h3>
    </div>
    <div class="why-ring" style="--p:{pct:.0f};"><b>{pct:.0f}%</b><span>MATCH</span></div>
  </div>
  <div class="why-body">
    <p class="why-hook">{_e(tagline)}</p>
    <p class="why-blurb">{_e(blurb)}</p>
    <div class="why-sec">Ang mga dahilan</div>
    <div class="why-reasons">{build_reason_cards(top.get("reasoning_trace", []))}</div>
    <div class="why-tiles">{tiles_html}</div>
    <div class="why-sec">Pwede kang maging</div>
    <div class="why-chips">{careers_html}</div>
    <div class="why-sec">Mga subjects na aaralin</div>
    <div class="why-chips">{subj_html}</div>
    <div class="why-demand"><span class="material-symbols-outlined">trending_up</span><div><b>Job Demand</b><span class="t">{_e(outlook)}</span></div></div>
  </div>
</div>
""")


SKILL_META = {
    "analytical":   ("functions",     "#38BDF8"),
    "technical":    ("terminal",      "#818CF8"),
    "creative":     ("palette",       "#FBBF24"),
    "social":       ("groups",        "#F472B6"),
    "enterprising": ("rocket_launch", "#FB923C"),
    "conventional": ("fact_check",    "#34D399"),
    "scientific":   ("science",       "#5EE1F0"),
    "practical":    ("construction",  "#A78BFA"),
}


def _skill_level(score: int) -> str:
    if score >= 80:
        return "ELITE"
    if score >= 62:
        return "STRONG"
    if score >= 40:
        return "SOLID"
    return "GROWING"


def render_skill_cards(profile: dict) -> None:
    desc_map = {d["key"]: d["desc"] for d in DIMENSIONS}
    ordered = sorted(DIM_KEYS, key=lambda k: profile[k], reverse=True)
    cards = ""
    for rank, k in enumerate(ordered, 1):
        score = int(round(profile[k]))
        icon, color = SKILL_META.get(k, ("star", "#6EA8FF"))
        label = DIM_LABELS[k]
        name, _, sub = label.partition(" (")
        sub = sub.rstrip(")")
        rank_badge = f'<span class="sk-rank">TOP {rank}</span>' if rank <= 3 else ""
        cards += (
            f'<div class="sk-card{" top" if rank <= 3 else ""}" style="--sk:{color};">{rank_badge}'
            f'<div class="sk-head"><div class="sk-ic"><span class="material-symbols-outlined">{icon}</span></div>'
            f'<div><div class="sk-name">{_e(name)}</div><div class="sk-sub">{_e(sub)}</div></div>'
            f'<div class="sk-pct"><b>{score}%</b><small>{_skill_level(score)}</small></div></div>'
            f'<div class="sk-bar"><span style="width:{score}%;"></span></div>'
            f'<p class="sk-desc">{_e(desc_map.get(k, ""))}</p></div>'
        )
    html(f'<div class="why-sec" style="margin-top:8px;">Ang 8 skill scores mo</div><div class="sk-wrap">{cards}</div>')


def _course_side_html(r: dict, cls: str, tag: str, uid: str) -> str:
    f = r["frame"]
    short, _ = f.get_slot("short_code")
    c1, c2 = f.get_slot("accent_colors")[0]
    lic, _ = f.get_slot("licensure_board")
    sal, _ = f.get_slot("salary_bracket_php")
    cl, _ = f.get_slot("cluster")
    scene = course_scene_svg(f.frame_id, c1, c2, short, uid, css_class="", show_label=False)
    return (
        f'<div class="vs-side {cls}"><div class="vs-img">{scene}'
        f'<div class="why-ring vs-ring" style="--p:{max(0, min(100, r["match"])):.0f};"><b>{r["match"]:.1f}%</b><span>MATCH</span></div></div>'
        f'<div class="vs-info"><div class="vs-tag">{tag}</div><div class="vs-name">{_e(f.name)}</div>'
        f'<div class="vs-chips"><span class="vs-chip">{_e(cl)}</span><span class="vs-chip">{_e(lic)}</span><span class="vs-chip">{_e(sal)}</span></div></div></div>'
    )


def render_compare_visual(ra: dict, rb: dict, profile: dict, contrast: dict) -> None:
    fa, fb = ra["frame"], rb["frame"]
    sa, _ = fa.get_slot("short_code")
    sb, _ = fb.get_slot("short_code")
    diff = ra["match"] - rb["match"]
    rows, wins_a, wins_b = "", 0, 0
    for k in DIM_KEYS:
        u, av, bv = profile[k], ra["tvec"][k], rb["tvec"][k]
        da, db = abs(u - av), abs(u - bv)
        win = "a" if da < db - 0.5 else ("b" if db < da - 0.5 else "")
        wins_a += win == "a"
        wins_b += win == "b"
        icon, color = SKILL_META.get(k, ("star", "#6EA8FF"))
        name = DIM_LABELS[k].split(" (")[0]
        chk = lambda w: ('<span class="win"><span class="material-symbols-outlined">check_circle</span>CLOSER</span>' if win == w else "")
        rows += (
            f'<div class="vs-row"><div class="vs-dim"><span class="material-symbols-outlined" style="color:{color};">{icon}</span><b>{_e(name)}</b>'
            f'<span class="vs-you">YOU {u:.0f}%</span></div>'
            f'<div class="vs-lab a"><em>{_e(sa)} · {av:.0f}%</em>{chk("a")}</div><div class="vs-bar a"><span style="width:{av:.0f}%;"></span><i class="you" style="left:{u:.0f}%;"></i></div>'
            f'<div class="vs-lab b"><em>{_e(sb)} · {bv:.0f}%</em>{chk("b")}</div><div class="vs-bar b"><span style="width:{bv:.0f}%;"></span><i class="you" style="left:{u:.0f}%;"></i></div></div>'
        )
    if wins_a == wins_b:
        verdict = (f"Halos magkapantay ang {sa} at {sb} para sa'yo ({wins_a} - {wins_b} sa 8 skills). "
                   "Ang magpapasya na ay ang gusto mong workplace, board exam, at career goal.")
    elif wins_a > wins_b:
        verdict = f"Mas malapit ang skills mo sa {sa}: nanalo siya sa {wins_a} sa 8 skills, at {wins_b} lang ang {sb}."
    else:
        verdict = f"Mas malapit ang skills mo sa {sb}: nanalo siya sa {wins_b} sa 8 skills, at {wins_a} lang ang {sa}."

    def rules_card(cls, title, rules):
        items = "".join(f"<li>{_e(r['condition'])} ({r['score_delta']:+.1f}%)</li>" for r in rules) or "<li>Walang extra bonus na para sa course na ito lang.</li>"
        return f'<div class="vs-rule {cls}"><h5>{title}</h5><ul style="margin:0 0 0 18px;padding:0;">{items}</ul></div>'

    html(f"""
<div class="vs-wrap">
{_course_side_html(ra, "a", "COURSE A", "cmpa")}
<div class="vs-mid"><div class="vs-badge">VS</div><div class="vs-diff">{diff:+.1f}%<br>DIFFERENCE</div></div>
{_course_side_html(rb, "b", "COURSE B", "cmpb")}
</div>
<div class="vs-verdict"><span class="material-symbols-outlined">balance</span><div><b>Verdict ni AURA</b><span class="t">{_e(verdict)}</span></div></div>
<div class="vs-rows">{rows}</div>
<div class="vs-rules">{rules_card("a", f"Extra matches para sa {_e(sa)}", contrast["unique_rules_a"])}{rules_card("b", f"Extra matches para sa {_e(sb)}", contrast["unique_rules_b"])}</div>
""")


def render_panel_view(top: dict) -> None:
    f = top["frame"]
    short, _ = f.get_slot("short_code")
    c1, c2 = f.get_slot("accent_colors")[0]

    section_head("psychology", "Expert System · Panel View",
                 "Kumpletong reasoning trace: IF-THEN rules, Certainty Factors, at Frame Inheritance para sa thesis panel.", "#8B5CF6")

    # A. fired rules
    section_head("rule", "A · Fired IF-THEN Rules", "Bawat rule na pumasa at kung gaano kalaki ang idinagdag nito sa match score.", "#A78BFA")
    rule_cards = ""
    for n, raw in enumerate(top.get("reasoning_trace", []), 1):
        bonus, body = "", raw
        m = re.match(r"^\[(.*?)\]\s*(.*)$", raw)
        if m:
            hdr, body = m.group(1), m.group(2)
            b = re.search(r"([+-]\d+(?:\.\d+)?%)", hdr)
            cf = re.search(r"CF\s*([+-]\d+(?:\.\d+)?)", hdr)
            bonus = (b.group(1) if b else "") + (f" · CF {cf.group(1)}" if cf else "")
        title, sep, rest = body.partition(": ")
        if not sep:
            title, rest = "Rule Fired", body
        bonus_html = f'<span class="why-bonus">{_e(bonus)}</span>' if bonus else ""
        rule_cards += (f'<div class="rule-card"><div class="rn">{n:02d}</div><div><div class="rt">{_e(title)}{bonus_html}</div>'
                       f'<div class="rb">{_e(rest)}</div></div></div>')
    html(f'<div class="rules-grid">{rule_cards or "<div class=rule-card><div class=rb>Matched based on your 8 skill scores.</div></div>"}</div>')

    # B. inheritance chain + KPIs
    section_head("account_tree", "B · Frame Inheritance Chain", "Root → Cluster → Course Frame. Ang course ay namamana ang slots ng parents niya.", "#22D3EE")
    chain = top["inheritance_chain"]
    icons = ["public", "hub", "school"]
    colors = ["#22D3EE", "#A78BFA", "#FF8A3D"]
    labels = ["ROOT FRAME", "CLUSTER FRAME", "COURSE FRAME"]
    nodes_html = ""
    for i, name in enumerate(chain):
        j = min(i, 2) if i < len(chain) - 1 else 2
        leaf = " leaf" if i == len(chain) - 1 else ""
        nodes_html += (f'<div class="chain-node{leaf}" style="--cn:{colors[j]};"><div class="ci"><span class="material-symbols-outlined">{icons[j]}</span></div>'
                       f'<div><div class="cl">{labels[j]}</div><div class="cn">{_e(name)}</div></div></div>')
        if i < len(chain) - 1:
            nodes_html += '<div class="chain-arrow"><span class="material-symbols-outlined">arrow_forward</span></div>'
    cf = top["certainty_factor"]
    cf_pct = max(0, min(100, (cf + 1) / 2 * 100))

    def kpi(icon, color, label, value, sub="", bar=None):
        bar_html = f'<div class="kbar"><span style="width:{bar:.0f}%;"></span></div>' if bar is not None else ""
        return (f'<div class="kpi" style="--kc:{color};"><div class="kh"><span class="material-symbols-outlined">{icon}</span>{label}</div>'
                f'<div class="kv">{value}</div><div class="ks">{sub}</div>{bar_html}</div>')

    kpis = (
        kpi("call_split", "#F472B6", "Inherited Slots", f"{top['inherited_count']}", "Galing sa Root at Cluster frames")
        + kpi("tune", "#5EE1F0", "Course-Specific Slots", f"{top['own_count']}", "Sariling slots ng course (override)")
        + kpi("target", "#6EA8FF", "Base Cosine Match", f"{top['base_match']:.1f}%", "Similarity ng 8D aptitude vector", top["base_match"])
        + kpi("add_circle", "#5EE0A0", "Production Rule Bonus", f"{top['rule_bonus']:+.1f}%", "Total na idinagdag ng fired rules")
        + kpi("verified", "#FBBF24", "Combined Certainty Factor", f"{cf:+.2f}", "MYCIN CF scale: -1.0 hanggang +1.0", cf_pct)
    )
    html(f'<div class="chain-flow">{nodes_html}</div><div class="kpi-grid">{kpis}</div>')

    # C. working memory
    section_head("memory", "C · Student Working Memory", "Mga facts na na-assert ng sagot mo sa Student_Profile_Frame.", "#FBBF24")
    sf = st.session_state.get("student_frame")
    strengths = list(sf.slots.get("dominant_strengths", [])) if sf else []
    str_html = ""
    label_to_key = {v: k for k, v in DIM_LABELS.items()}
    for sname in strengths:
        icon, color = SKILL_META.get(label_to_key.get(sname, ""), ("star", "#6EA8FF"))
        str_html += f'<span class="wm-str" style="--sk:{color};"><span class="material-symbols-outlined">{icon}</span>{_e(sname)}</span>'
    cells = ""
    for k, v in (sf.slots.items() if sf else []):
        if k in ("aptitude_signature", "dominant_strengths", "answered_stages"):
            continue
        cells += f'<div class="wm-cell"><div class="wl">{_e(SLOT_FRIENDLY_NAMES.get(k, k))}</div><div class="wv">{_e(v)}</div></div>'
    if not cells:
        cells = '<div class="wm-cell"><div class="wl">Profile</div><div class="wv">Sample Profile</div></div>'
    html(f'<div class="chat-sec" style="margin-top:0;">Top 3 Dominant Strengths</div><div class="wm-strengths">{str_html}</div>'
         f'<div class="chat-sec">Asserted Slot Values</div><div class="wm-grid">{cells}</div>')

    section_head("fact_check", "Rule Execution Audit Table", "Kumpletong listahan ng rules na na-fire para sa #1 course.", "#34D399")
    st.dataframe(top["fired_rules"], use_container_width=True, hide_index=True)

    with st.expander("Inspect All Inherited & Course-Specific Frame Slots", expanded=False):
        slot_rows = []
        for slot_name, info in top["resolved_slots"].items():
            if slot_name not in ("banner_uri", "photo_url", "accent_colors", "aptitude_vector", "emoji"):
                val = info["value"]
                if isinstance(val, list):
                    val = ", ".join(str(x) for x in val)
                slot_rows.append({
                    "Slot Name": slot_name,
                    "Value": str(val),
                    "Came From Frame": info["source"],
                    "Status": info["status"],
                })
        st.dataframe(slot_rows, use_container_width=True, hide_index=True)


def render_result() -> None:
    base_profile = st.session_state.profile
    base_results = st.session_state.results

    # Compact Filter / What-If Bar
    with st.expander("Filter Courses or Adjust Skill Scores (What-If Tool)", expanded=False):
        fcol1, fcol2, fcol3 = st.columns([1, 1, 1.2])
        with fcol1:
            no_board_only = st.checkbox("Courses Without Board Exam Only", value=False)
        with fcol2:
            four_yr_only = st.checkbox("4-Year Courses Only", value=False)
        with fcol3:
            use_sim = st.toggle("Adjust My 8 Skill Scores Manually", value=False)

        if use_sim:
            sim_raw = {}
            s_cols = st.columns(4)
            for idx, d in enumerate(DIMENSIONS):
                with s_cols[idx % 4]:
                    sim_raw[d["key"]] = st.slider(
                        d["label"].split(" ")[0],
                        min_value=0,
                        max_value=100,
                        value=int(round(base_profile[d["key"]])),
                        key=f"sim_{d['key']}",
                    )
            sim_vec = normalize_to_100(sim_raw)
            sim_top_dims = sorted(DIM_KEYS, key=lambda k: sim_vec[k], reverse=True)[:3]
            base_sf = st.session_state.get("student_frame")
            sim_slots = dict(base_sf.slots) if base_sf else {}
            sim_slots["aptitude_signature"] = sim_vec
            sim_slots["dominant_strengths"] = [DIM_LABELS[k] for k in sim_top_dims]
            sim_sf = Frame(
                frame_id="student_simulated_01",
                name="Student_Profile_Frame (Adjusted)",
                parent=None,
                slots=sim_slots,
            )
            active_profile = sim_vec
            active_results = ENGINE.infer(sim_sf)
        else:
            active_profile = base_profile
            active_results = base_results

        filtered_results = []
        for r in active_results:
            lic_val, _ = r["frame"].get_slot("licensure_board")
            dur_val, _ = r["frame"].get_slot("degree_duration")
            if no_board_only and "Non-Board" not in str(lic_val):
                continue
            if four_yr_only and not str(dur_val).startswith("4 Years"):
                continue
            filtered_results.append(r)

        if not filtered_results:
            st.warning("No courses matched that filter. Showing all ranked courses.")
            filtered_results = active_results

    profile = active_profile
    results = filtered_results
    top = results[0]
    f = top["frame"]

    short, _ = f.get_slot("short_code")
    cluster, _ = f.get_slot("cluster")
    tagline, _ = f.get_slot("tagline")
    blurb, _ = f.get_slot("blurb")
    careers, _ = f.get_slot("career_roles")
    subjects, _ = f.get_slot("core_subjects")
    salary, _ = f.get_slot("salary_bracket_php")
    outlook, _ = f.get_slot("industry_outlook")
    banner_uri, _ = f.get_slot("banner_uri")
    photo_url, _ = f.get_slot("photo_url")
    licensure, _ = f.get_slot("licensure_board")
    tools, _ = f.get_slot("core_tools")
    tuition, _ = f.get_slot("tuition_tier")
    duration, _ = f.get_slot("degree_duration")
    c1, c2 = f.get_slot("accent_colors")[0]
    hero_icon_svg = get_3d_icon_svg(f.frame_id, 60, c1, c2)

    persona = get_career_persona(cluster)
    # Top Recommendation Banner (Spotify-Wrapped Style Persona + #1 Course Match)
    html(f"""
<div class="result-hero" style="--accent:{persona['accent']};">
  <div style="display:flex;align-items:center;justify-content:space-between;gap:18px;flex-wrap:wrap;">
    <div style="flex:1;min-width:260px;">
      <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">
        <div class="badge">#1 MATCH · {top['match']:.1f}%</div>
        <span style="display:inline-flex;align-items:center;gap:6px;padding:5px 12px;border-radius:999px;background:rgba(255,255,255,0.06);border:1px solid var(--line);color:var(--tx2);font-size:12px;font-weight:600;">
          <span class="material-symbols-outlined" style="font-size:15px;color:{persona['accent']};">{persona['icon']}</span>{persona['title']}
        </span>
      </div>
      <div style="display:flex;align-items:center;gap:14px;margin-top:16px;">
        <div class="icon-wrap">{get_3d_icon_svg(f.frame_id, 48, c1, c2)}</div>
        <div>
          <h2>{f.name} ({short})</h2>
          <div class="res-meta">{cluster} · {duration} · {licensure}</div>
        </div>
      </div>
    </div>
    {course_scene_svg(f.frame_id, c1, c2, short, "hero", css_class="res-thumb", show_label=False)}
  </div>
  <div class="persona-card">
    <div>
      <div class="persona-lbl">Your career archetype</div>
      <div class="persona-ttl">{persona['title']}</div>
      <div class="persona-txt">{persona['summary']}</div>
    </div>
    <div class="pay-box"><div class="pay-lbl">STARTING PAY</div><div class="pay-val">{salary}</div></div>
  </div>
  <p class="tagline">{tagline}</p>
</div>
""")

    # Student-First Tabs + Dedicated Defense Panel Proof Tab
    R_FIT, R_CMP, R_TOP5, R_PANEL = "Bakit Ito Swak", "I-compare", "Top 5", "Expert System (Panel View)"
    res_tab = tab_nav([R_FIT, R_CMP, R_TOP5, R_PANEL], "tabnav_result",
                      [":material/bolt:", ":material/compare_arrows:", ":material/leaderboard:", ":material/psychology:"])

    # TAB 1: Clear, Student-Friendly Explanation + Full Career & Skill Breakdown
    if res_tab == R_FIT:
        render_why_card(top, f, c1, c2)
        render_skill_cards(profile)

    # TAB 2: Course Comparison & Session Comparison
    if res_tab == R_CMP:
        section_head("compare_arrows", "Head-to-Head Compare", "Pumili ng dalawang courses at tingnan kung alin ang mas malapit sa skills mo.", "#FF8A3D")
        course_names = [f"{r['frame'].name} ({r['match']:.1f}%)" for r in results]
        cc1, cc2 = st.columns(2)
        with cc1:
            idx_ca = st.selectbox("Course A", range(len(results)), index=0, format_func=lambda i: course_names[i], key="cf_course_a")
        with cc2:
            idx_cb = st.selectbox("Course B", range(len(results)), index=min(1, len(results)-1), format_func=lambda i: course_names[i], key="cf_course_b")

        contrast = ENGINE.explain_contrast(results[idx_ca], results[idx_cb], profile)
        render_compare_visual(results[idx_ca], results[idx_cb], profile, contrast)

        history = st.session_state.get("run_history", [])
        section_head("history", "Compare Previous Runs", "Ihambing ang resulta ng dalawang assessment na ginawa mo.", "#5EE1F0")
        if len(history) < 2:
            st.info("Try at least two profiles (or test a sample student from Home) to compare results side-by-side here.")
        else:
            c_sel1, c_sel2 = st.columns(2)
            labels = [h["label"] for h in history]
            with c_sel1:
                idx_a = st.selectbox("Run A:", range(len(labels)), index=max(0, len(labels) - 2), format_func=lambda i: labels[i], key="cmp_run_a")
            with c_sel2:
                idx_b = st.selectbox("Run B:", range(len(labels)), index=len(labels) - 1, format_func=lambda i: labels[i], key="cmp_run_b")

            run_a, run_b = history[idx_a], history[idx_b]
            a_top1, b_top1 = run_a["top3"][0], run_b["top3"][0]
            a_top2, b_top2 = run_a["top3"][1], run_b["top3"][1]
            a_top3, b_top3 = run_a["top3"][2], run_b["top3"][2]
            comp_rows = [
                {"Item": "SHS Strand", run_a["label"]: run_a["strand"], run_b["label"]: run_b["strand"]},
                {"Item": "Board Exam Preference", run_a["label"]: run_a["licensure_pref"], run_b["label"]: run_b["licensure_pref"]},
                {"Item": "Top 3 Strengths", run_a["label"]: run_a["dominant_strengths"], run_b["label"]: run_b["dominant_strengths"]},
                {"Item": "#1 Course Match", run_a["label"]: f"{a_top1['name']} ({a_top1['match']:.1f}%)", run_b["label"]: f"{b_top1['name']} ({b_top1['match']:.1f}%)"},
                {"Item": "#1 Board Exam", run_a["label"]: a_top1["licensure"], run_b["label"]: b_top1["licensure"]},
                {"Item": "#1 Starting Pay", run_a["label"]: a_top1["salary"], run_b["label"]: b_top1["salary"]},
                {"Item": "#2 Match", run_a["label"]: f"{a_top2['name']} ({a_top2['match']:.1f}%)", run_b["label"]: f"{b_top2['name']} ({b_top2['match']:.1f}%)"},
                {"Item": "#3 Match", run_a["label"]: f"{a_top3['name']} ({a_top3['match']:.1f}%)", run_b["label"]: f"{b_top3['name']} ({b_top3['match']:.1f}%)"},
            ]
            st.dataframe(comp_rows, use_container_width=True, hide_index=True)

    # TAB 3: Top 5 Ranked Matches
    if res_tab == R_TOP5:
        rows = ""
        for i, r in enumerate(results[:5], 1):
            tr = r["frame"]
            get = lambda k: tr.get_slot(k)[0]
            tc1, tc2 = get("accent_colors")
            rank_cls = f"rank-{i}" if i <= 4 else "rank-1"
            rows += (
                f'<div class="t5"><div class="t5-ic">{get_3d_icon_svg(tr.frame_id, 40, tc1, tc2)}</div>'
                f'<div class="t5-main"><h3>{i}. {_e(tr.name)}</h3>'
                f'<div class="t5-meta">{_e(get("cluster"))} · {_e(get("licensure_board"))} · <b>{_e(get("salary_bracket_php"))}</b></div></div>'
                f'<div class="t5-tag">{_e(get("tagline"))}</div>'
                f'<div class="t5-pct">{r["match"]:.1f}%</div>'
                f'<div class="meter {rank_cls}"><span style="width:{r["match"]:.0f}%;"></span></div></div>'
            )
        html(f'<div class="t5-list">{rows}</div>')

    # TAB 4: Full Intelligent Systems & Panel Defense Proof (Rules, Certainty Factors, Frame Inheritance)
    if res_tab == R_PANEL:
        render_panel_view(top)

    # Clean Bottom Action Row
    html('<div style="height:12px;"></div>')
    report = build_pdf_report(profile, results, DIMENSIONS)
    c1, c2 = st.columns([1, 1])
    with c1:
        st.download_button(
            "DOWNLOAD MY RESULTS (PDF)",
            icon=":material/download:",
            data=report,
            file_name=f"aura_course_report_{datetime.now():%Y%m%d_%H%M}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with c2:
        if st.button("TAKE ASSESSMENT AGAIN", use_container_width=True, key="retake_btn", type="secondary", icon=":material/replay:"):
            reset_assessment("quiz")
            st.rerun()


# =============================================================================
# 8. ROUTER + ENTRY POINT
# =============================================================================

def reset_assessment(page: str) -> None:
    """Clear the last run so nothing from it shows before the new quiz is answered."""
    st.session_state.update(page=page, answers={}, qstep=0, student_frame=None, profile=None, results=None)
    st.session_state.pop("tabnav_result_sel", None)


def init_state() -> None:
    defaults = {
        "page": "home",
        "answers": {},
        "qstep": 0,
        "student_frame": None,
        "profile": None,
        "results": None,
        "run_history": [],
        "chat_history": [
            {
                "role": "bot",
                "text": "Welcome to **AURA**! Ask me anything about Philippine college courses, PRC board exams, starting salaries, or scholarships.",
            }
        ],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def main() -> None:
    init_state()
    st.markdown(get_ui_css(), unsafe_allow_html=True)
    render_ai_background()
    render_nav()

    page = st.session_state.page
    if page == "home":
        render_home()
    elif page == "quiz":
        render_quiz()
    elif page == "result":
        if st.session_state.results is None:
            st.session_state.page = "home"
            st.rerun()
        else:
            render_result()
    else:
        render_home()

    render_floating_advisor()


if __name__ == "__main__":
    main()
