# =============================================================================
# frame_engine.py — Symbolic Frame-Based Expert System Engine (Topic 3)
# AURA FRAME — Knowledge Representation, Upward Inheritance & Inference Engine
# =============================================================================

import base64
import math
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

DIMENSIONS = [
    {"key": "analytical", "label": "Analytical (Logic & Math)", "emoji": "", "desc": "Magaling mag-solve ng math, logic puzzles, at mag-analyze ng data"},
    {"key": "technical", "label": "Technical (Computers & Tech)", "emoji": "", "desc": "Mahilig sa coding, gadgets, troubleshooting, at computer systems"},
    {"key": "creative", "label": "Creative (Art & Design)", "emoji": "", "desc": "Mahilig mag-drawing, mag-design, mag-edit, at gumawa ng bagong ideas"},
    {"key": "social", "label": "Social (People & Helping)", "emoji": "", "desc": "Magaling makipag-usap, magturo, makinig, at tumulong sa kapwa"},
    {"key": "enterprising", "label": "Enterprising (Business & Lead)", "emoji": "", "desc": "Mahilig mag-negosyo, mag-lead ng grupo, at mag-organize ng events"},
    {"key": "conventional", "label": "Conventional (Organized & Detail)", "emoji": "", "desc": "Maayos sa records, numbers, budgeting, at sumusunod sa malinaw na proseso"},
    {"key": "scientific", "label": "Scientific (Science & Research)", "emoji": "", "desc": "Curious sa biology, chemistry, experiments, at medical o lab discoveries"},
    {"key": "practical", "label": "Practical (Hands-On & Building)", "emoji": "", "desc": "Mas gusto ang actual na gawa, pagbuo ng bagay, makina, o field work"},
]

DIM_KEYS = [d["key"] for d in DIMENSIONS]
DIM_LABELS = {d["key"]: d["label"] for d in DIMENSIONS}
DIM_EMOJI = {d["key"]: d["emoji"] for d in DIMENSIONS}

CONSULTATION_QUESTIONS = [
    {
        "id": "q1",
        "slot_target": "shs_strand_background",
        "badge": "STEP 1 OF 10 · ANG SHS STRAND MO",
        "text": "Anong Senior High School (SHS) strand o track ang kinukuha mo (o pinakagusto mong kunin)?",
        "rationale": "Strand mo ang starting point natin! Dito magsisimula ang paghahanap ng courses na swak sa SHS subjects mo.",
        "choices": [
            {"label": "STEM (Science, Technology, Engineering & Math)", "weights": {"analytical": 1.6, "scientific": 1.6, "technical": 1.2, "practical": 1.0}, "slot_assert": ("shs_strand", "STEM")},
            {"label": "TVL-ICT (Computer Programming, Animation o Tech)", "weights": {"technical": 2.2, "analytical": 1.2, "practical": 1.0}, "slot_assert": ("shs_strand", "TVL-ICT")},
            {"label": "ABM (Accountancy, Business & Management)", "weights": {"enterprising": 1.8, "conventional": 1.8, "analytical": 0.8}, "slot_assert": ("shs_strand", "ABM")},
            {"label": "HUMSS (Humanities & Social Sciences — Writing, Psych, Law, Teaching)", "weights": {"social": 2.4, "creative": 1.4, "scientific": 0.8, "analytical": 0.6}, "slot_assert": ("shs_strand", "HUMSS")},
            {"label": "Arts & Design Track (Drawing, Media, Music, Theater o Design)", "weights": {"creative": 2.4, "practical": 0.8, "technical": 0.6}, "slot_assert": ("shs_strand", "Arts & Design")},
            {"label": "TVL-Industrial Arts / Home Economics (Culinary, Tourism, Drafting, Electronics)", "weights": {"practical": 2.0, "social": 1.0, "enterprising": 0.8}, "slot_assert": ("shs_strand", "TVL-IA/HE")},
            {"label": "GAS (General Academic Strand / Nag-e-explore pa ng options)", "weights": {"analytical": 0.8, "social": 0.8, "creative": 0.8, "enterprising": 0.8}, "slot_assert": ("shs_strand", "GAS")},
        ],
    },
    {
        "id": "q2",
        "slot_target": "primary_cognitive_interest",
        "badge": "STEP 2 OF 10 · LIBANGAN AT HILIG MO",
        "text": "Kapag free time mo at walang assignment, anong gawain ang pinaka-nag-eenjoy ka?",
        "rationale": "Ano'ng ginagawa mo kahit walang nag-uutos? Diyan madalas nagtatago ang course na bagay sa'yo!",
        "choices": [
            {"label": "⌨ Mag-explore ng computers, coding, websites, o mag-ayos ng PC/phone", "weights": {"technical": 2.4, "analytical": 1.4}, "slot_assert": ("primary_interest", "Software & Systems")},
            {"label": "Mag-compute, mag-budget, mag-analyze ng stats, o mag-solve ng math puzzles", "weights": {"analytical": 2.0, "conventional": 1.8}, "slot_assert": ("primary_interest", "Quantitative & Data")},
            {"label": "Mag-drawing, mag-edit ng videos/photos, mag-design, o gumawa ng digital art", "weights": {"creative": 2.4, "technical": 0.7}, "slot_assert": ("primary_interest", "Visual & Spatial Design")},
            {"label": "Mag-assemble, mag-kumpuni ng gadgets/appliances, o gumawa ng miniature/models", "weights": {"practical": 2.4, "technical": 0.9, "scientific": 0.6}, "slot_assert": ("primary_interest", "Hardware & Construction")},
            {"label": "Magbasa tungkol sa health, medicine, psychology, o mag-alaga ng iba", "weights": {"scientific": 1.8, "social": 2.0}, "slot_assert": ("primary_interest", "Health & Behavioral Care")},
            {"label": "Mag-benta online, mag-plano ng small business, o mag-organize ng school events", "weights": {"enterprising": 2.2, "social": 1.2, "conventional": 0.6}, "slot_assert": ("primary_interest", "Leadership & Enterprise")},
            {"label": "Mag-tutor sa kaklase, magsulat ng stories/articles, o makipagkwentuhan at magpayo", "weights": {"social": 2.4, "creative": 0.8}, "slot_assert": ("primary_interest", "Teaching & Communication")},
        ],
    },
    {
        "id": "q3",
        "slot_target": "quantitative_tolerance",
        "badge": "STEP 3 OF 10 · KUMPORTABLENG LEVEL NG MATH",
        "text": "Sa kolehiyo, gaano karaming Math ang okay at komportable kang pag-aralan?",
        "rationale": "Team Math ka ba o Team Hands-on? Para walang jumpscare pagdating ng college subjects!",
        "choices": [
            {"label": "Heavy Math & Physics (Calculus at Engineering Math — game ako diyan!)", "weights": {"analytical": 2.2, "scientific": 1.4, "practical": 1.0}, "slot_assert": ("math_level", "Advanced Calculus & Physics")},
            {"label": "Logic & Coding Math (Algorithms at Computer Science Math)", "weights": {"analytical": 2.2, "technical": 1.8}, "slot_assert": ("math_level", "Discrete Math & Algorithms")},
            {"label": "Statistics & Data (Graphs, surveys, probability, at research numbers)", "weights": {"analytical": 2.0, "scientific": 1.4, "conventional": 1.2}, "slot_assert": ("math_level", "Statistics & Probability")},
            {"label": "Business & Money Math (Accounting, budgeting, tax, at financial computation)", "weights": {"conventional": 2.4, "analytical": 1.4}, "slot_assert": ("math_level", "Accounting & Financial Math")},
            {"label": "Basic Programming Logic (Practical IT math, hindi sobrang pure calculus)", "weights": {"technical": 1.8, "analytical": 1.2, "practical": 0.8}, "slot_assert": ("math_level", "Applied Computing Logic")},
            {"label": "Konting Basic Math lang (Mas gusto ko ang writing, design, health care, o hospitality)", "weights": {"creative": 1.0, "social": 1.2, "enterprising": 0.8}, "slot_assert": ("math_level", "Basic / Applied")},
        ],
    },
    {
        "id": "q4",
        "slot_target": "problem_solving_heuristic",
        "badge": "STEP 4 OF 10 · PAANO KA MAG-SOLVE NG PROBLEMA",
        "text": "Kapag may mahirap na project o problema, ano ang una mong ginagawa?",
        "rationale": "Planner, builder, researcher o storyteller? Ilabas na ang main character energy mo!",
        "choices": [
            {"label": "Hinahati ko sa step-by-step logic o rules para ma-automate o ma-code", "weights": {"technical": 2.0, "analytical": 1.8}, "slot_assert": ("reasoning_style", "Algorithmic")},
            {"label": "Nagre-research ako, nagte-test, at naghahanap ng scientific proof o facts", "weights": {"scientific": 2.4, "analytical": 1.2}, "slot_assert": ("reasoning_style", "Empirical / Scientific")},
            {"label": "Ini-imagine ko kung paano ito itatayo, idodrowing, o bubuuin nang actual", "weights": {"practical": 2.2, "creative": 1.0, "analytical": 0.8}, "slot_assert": ("reasoning_style", "Structural & Spatial")},
            {"label": "Chine-check ko nang mabuti ang records, checklist, at bawat detalye para walang mali", "weights": {"conventional": 2.4, "analytical": 1.0}, "slot_assert": ("reasoning_style", "Systematic & Audit")},
            {"label": "Kinakausap at iniintindi ko muna ang nararamdaman at kailangan ng mga taong involved", "weights": {"social": 2.4, "scientific": 0.8}, "slot_assert": ("reasoning_style", "Human-Centered")},
            {"label": "Nag-iisip ako ng diskarte, plano, at paano mapapaganda ang resulta ng buong team", "weights": {"enterprising": 2.2, "social": 0.8, "conventional": 0.6}, "slot_assert": ("reasoning_style", "Strategic / Executive")},
            {"label": "Inaayos ko ang visuals, layout, at storytelling para maging maganda at malinaw", "weights": {"creative": 2.4, "technical": 0.6}, "slot_assert": ("reasoning_style", "Creative Synthesis")},
        ],
    },
    {
        "id": "q5",
        "slot_target": "domain_tools_affinity",
        "badge": "STEP 5 OF 10 · TOOLS AT GAMIT NA GUSTO MONG MATUTUNAN",
        "text": "Alin sa mga tools o gamit na ito ang pinaka-exciting para sa'yo na matutunan sa college?",
        "rationale": "Mula coding apps hanggang cameras at hospital gadgets: ano'ng gamit ang gusto mong hawakan araw-araw?",
        "choices": [
            {"label": "Programming Languages, Databases, Cloud & AI Tools (Python, SQL, Git)", "weights": {"technical": 2.4, "analytical": 1.2}, "slot_assert": ("preferred_tools", "Computing & Cloud Stack")},
            {"label": "Blueprints, AutoCAD, 3D Building Models & Engineering Lab Equipment", "weights": {"practical": 2.0, "analytical": 1.4, "technical": 1.0}, "slot_assert": ("preferred_tools", "Engineering CAD & Lab Gear")},
            {"label": "Photoshop, Illustrator, Figma, Blender 3D, Cameras & Game Engines", "weights": {"creative": 2.4, "technical": 0.9}, "slot_assert": ("preferred_tools", "Creative & 3D Studio Suite")},
            {"label": "Stethoscope, Microscopes, Lab Test Kits & Medical/Hospital Protocols", "weights": {"scientific": 2.0, "social": 1.6, "practical": 1.0}, "slot_assert": ("preferred_tools", "Clinical & Medical Protocols")},
            {"label": "Excel Spreadsheets, Accounting Ledgers & Company Finance Software", "weights": {"conventional": 2.4, "analytical": 1.0}, "slot_assert": ("preferred_tools", "Financial & ERP Systems")},
            {"label": "Social Media Analytics, Business Pitch Decks & Event Management Tools", "weights": {"enterprising": 2.0, "social": 1.2, "conventional": 0.8}, "slot_assert": ("preferred_tools", "Business & Growth Suite")},
            {"label": "Teaching Modules, Counseling/Psych Tests & Legal/Research References", "weights": {"social": 2.2, "scientific": 1.0, "creative": 0.6}, "slot_assert": ("preferred_tools", "Educational & Psych Assessment")},
        ],
    },
    {
        "id": "q6",
        "slot_target": "work_environment_preference",
        "badge": "STEP 6 OF 10 · DREAM WORKPLACE MO",
        "text": "Pagka-graduate mo, saan mo pinakagustong magtrabaho araw-araw?",
        "rationale": "Opisina, lab, field o work-from-anywhere? Piliin na ang future workspace mo!",
        "choices": [
            {"label": "Tech Company / Work-From-Home — gumagawa ng apps, websites, o software", "weights": {"technical": 2.2, "analytical": 1.0}, "slot_assert": ("work_setting", "Remote / Global Tech")},
            {"label": "Construction Sites, Factories, Power Plants o Architecture Studios", "weights": {"practical": 2.2, "analytical": 1.0, "scientific": 0.8}, "slot_assert": ("work_setting", "Field Sites, Plants & Studios")},
            {"label": "Hospitals, Diagnostic Clinics, Pharmacies o Health Centers", "weights": {"social": 2.2, "scientific": 1.6, "practical": 0.8}, "slot_assert": ("work_setting", "Hospitals & Clinical Care")},
            {"label": "Schools, Universities, Guidance Offices o Government/Law Agencies", "weights": {"social": 2.2, "scientific": 0.9, "conventional": 0.6}, "slot_assert": ("work_setting", "Academe, HR & Counseling")},
            {"label": "Corporate Offices, Banks, Auditing Firms o Sariling Business", "weights": {"conventional": 2.0, "enterprising": 1.4}, "slot_assert": ("work_setting", "Corporate & Finance")},
            {"label": "Hotels, Resorts, Airlines, Cruise Ships o Tourism & Events", "weights": {"social": 1.8, "enterprising": 1.8, "practical": 1.0}, "slot_assert": ("work_setting", "Hospitality & Tourism")},
            {"label": "Media Networks, Design Agencies, Animation o Game Studios", "weights": {"creative": 2.4, "practical": 0.8}, "slot_assert": ("work_setting", "Creative & Design Studios")},
        ],
    },
    {
        "id": "q7",
        "slot_target": "team_collaboration_role",
        "badge": "STEP 7 OF 10 · ROLE MO SA GROUP PROJECTS",
        "text": "Sa group work sa school, anong task ang madalas ibinibigay sa'yo dahil magaling ka roon?",
        "rationale": "Sa group project, ano'ng role mo? Diyan natin makikita kung anong career ang babagay sa'yo!",
        "choices": [
            {"label": "Tech / Logic Brain — nag-iisip ng solution, formula, o system flow", "weights": {"analytical": 2.0, "technical": 2.0}, "slot_assert": ("team_role", "Technical Architect")},
            {"label": "Hands-On Maker — gumagawa ng actual prototype, model, o physical output", "weights": {"practical": 2.4, "technical": 0.8}, "slot_assert": ("team_role", "Hands-On Builder")},
            {"label": "Leader / Presenter — nag-a-assign ng tasks at nagre-report sa harap ng klase", "weights": {"enterprising": 2.4, "social": 1.2}, "slot_assert": ("team_role", "Executive Presenter")},
            {"label": "Organizer / Checker — nag-aayos ng budget, research data, at final formatting", "weights": {"conventional": 2.2, "analytical": 1.2}, "slot_assert": ("team_role", "Data & Audit Officer")},
            {"label": "Designer / Editor — gumagawa ng PowerPoint design, poster, video, o artwork", "weights": {"creative": 2.4, "technical": 0.6}, "slot_assert": ("team_role", "Creative Director")},
            {"label": "Interviewer / People Person — nakikipag-usap sa respondents at nag-aalaga sa team", "weights": {"social": 2.4, "scientific": 0.6}, "slot_assert": ("team_role", "People & Care Lead")},
        ],
    },
    {
        "id": "q8",
        "slot_target": "licensure_board_preference",
        "badge": "STEP 8 OF 10 · BOARD EXAM O NON-BOARD?",
        "text": "Gusto mo ba ng course na may PRC Board Exam pagka-graduate (para maging Licensed Professional)?",
        "rationale": "Board exam o non-board? May glow-up path sa dalawa: Engineer, Nurse, CPA, Teacher sa isa, at IT, ComSci, Business, Multimedia Arts sa isa pa.",
        "choices": [
            {"label": "Oo, gusto ko ng may PRC Board Exam (hal. Engineer, Architect, CPA, Nurse, MedTech, Teacher, Criminologist)", "weights": {"conventional": 1.0, "scientific": 0.8, "practical": 0.8, "social": 0.8}, "slot_assert": ("licensure_pref", "PRC Board Preferred")},
            {"label": "Mas gusto ko ang Non-Board Course — skills at portfolio agad pagka-graduate (hal. IT, ComSci, Business, Tourism, Multimedia Arts)", "weights": {"technical": 1.2, "creative": 1.0, "enterprising": 1.0}, "slot_assert": ("licensure_pref", "Non-Board Preferred")},
            {"label": "Kahit alin! Basta bagay sa skills at pangarap ko", "weights": {"analytical": 0.5, "social": 0.5, "technical": 0.5, "enterprising": 0.5}, "slot_assert": ("licensure_pref", "Flexible")},
        ],
    },
    {
        "id": "q9",
        "slot_target": "study_duration_commitment",
        "badge": "STEP 9 OF 10 · HABA NG PAG-AARAL SA COLLEGE",
        "text": "Ilang taon sa college ang okay sa'yo bago ka magsimulang magtrabaho?",
        "rationale": "Karamihan ng courses ay 4 years, pero ang BS Architecture ay 5 years + apprenticeship. Ready ka ba sa haba ng journey?",
        "choices": [
            {"label": "4 Years Standard — gusto ko nang maka-graduate at magtrabaho agad after 4 years", "weights": {"technical": 0.8, "enterprising": 0.8, "conventional": 0.6}, "slot_assert": ("duration_pref", "4 Years Standard")},
            {"label": "Okay lang kahit 5 Years + Apprenticeship kung para sa pangarap kong course (hal. Architecture)", "weights": {"creative": 1.6, "practical": 1.4, "analytical": 0.6}, "slot_assert": ("duration_pref", "5+ Years Extended")},
            {"label": "Okay lang ang 4 Years + Hospital Duty o Board Exam Review (hal. Nursing, MedTech, CPA, Engineering)", "weights": {"scientific": 1.2, "social": 1.0, "conventional": 1.0, "practical": 0.8}, "slot_assert": ("duration_pref", "4 Years + Board/Clinical")},
        ],
    },
    {
        "id": "q10",
        "slot_target": "career_impact_goal",
        "badge": "STEP 10 OF 10 · PANGARAP MO AFTER 5–10 YEARS",
        "text": "Pagkalipas ng 5 hanggang 10 taon, ano ang pinaka-nakaka-proud na achievement para sa'yo?",
        "rationale": "Last level na! Sabihin mo ang dream mo para swak ang course hanggang sa future mo.",
        "choices": [
            {"label": "Makagawa ng sikat na apps, games, AI systems, o maging top IT/Cybersecurity expert", "weights": {"technical": 2.4, "analytical": 1.6}, "slot_assert": ("career_vision", "Tech & AI Innovation")},
            {"label": "Makapagpatayo ng mga gusali, tulay, bahay, o makagawa ng modern machines", "weights": {"practical": 2.4, "analytical": 1.2, "creative": 0.6}, "slot_assert": ("career_vision", "Infrastructure & Engineering")},
            {"label": "Makapag-alaga ng pasyente, makatulong sa mental health, o maging inspirasyon bilang teacher/public servant", "weights": {"social": 2.6, "scientific": 1.2}, "slot_assert": ("career_vision", "Healthcare & Human Dev")},
            {"label": "Maging CPA, corporate manager, hotel/airline leader, o may-ari ng sariling business", "weights": {"enterprising": 2.2, "conventional": 1.8}, "slot_assert": ("career_vision", "Business & Finance Leadership")},
            {"label": "Maging architect, interior/product designer, filmmaker, o game studio artist", "weights": {"creative": 2.6, "practical": 0.8, "technical": 0.6}, "slot_assert": ("career_vision", "Creative & Spatial Mastery")},
            {"label": "Makatuklas ng medical/scientific breakthroughs o maging data & policy researcher", "weights": {"scientific": 2.2, "analytical": 2.0}, "slot_assert": ("career_vision", "Research & Data Discovery")},
        ],
    },
]

GAME_QUESTIONS = CONSULTATION_QUESTIONS

# =============================================================================
# 3D ISOMETRIC SVG VECTOR GRAPHICS ENGINE (ZERO EMOJIS)
# =============================================================================

def get_3d_icon_svg(icon_key: str, size: int = 38, c1: str = "#8B5CF6", c2: str = "#22D3EE") -> str:
    """Generates a custom 3D isometric vector icon SVG per question/domain (zero Unicode emojis)."""
    k = (icon_key or "default").lower()
    uid = f"ico_{abs(hash((k, size, c1, c2))) % 999999}"

    if k in ("analytical", "bsds", "bsa", "bsma", "bsca", "math"):
        glyph = """
        <polygon points="32,14 48,23 32,32 16,23" fill="rgba(255,255,255,0.92)"/>
        <rect x="21" y="34" width="5" height="12" rx="1.5" fill="#FFFFFF"/>
        <rect x="29.5" y="28" width="5" height="18" rx="1.5" fill="#FFFFFF"/>
        <rect x="38" y="22" width="5" height="24" rx="1.5" fill="#FFFFFF"/>
        """
    elif k in ("technical", "bsit", "bscs", "bsis", "bscyber", "bsemc", "tech"):
        glyph = """
        <polyline points="24,23 16,32 24,41" fill="none" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
        <polyline points="40,23 48,32 40,41" fill="none" stroke="#FFFFFF" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>
        <line x1="35" y1="20" x2="29" y2="44" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round"/>
        """
    elif k in ("creative", "bsarch", "bsmma", "bsid", "bfaind", "bacomm", "design"):
        glyph = """
        <polygon points="32,13 49,30 32,47 15,30" fill="none" stroke="#FFFFFF" stroke-width="3.2"/>
        <polygon points="32,20 42,30 32,40 22,30" fill="rgba(255,255,255,0.9)"/>
        <circle cx="32" cy="30" r="3.5" fill="#07061A"/>
        """
    elif k in ("social", "bsn", "bspsy", "bsed", "bssw", "bapolsci", "bais", "health"):
        glyph = """
        <circle cx="32" cy="21" r="6.5" fill="#FFFFFF"/>
        <path d="M18,46 C18,34 46,34 46,46 Z" fill="rgba(255,255,255,0.9)"/>
        <rect x="30" y="37" width="4" height="10" rx="1" fill="#07061A"/>
        <rect x="27" y="40" width="10" height="4" rx="1" fill="#07061A"/>
        """
    elif k in ("enterprising", "bsba", "bshm", "bsentrep", "bstm", "biz"):
        glyph = """
        <polygon points="32,13 46,27 38,27 38,48 26,48 26,27 18,27" fill="rgba(255,255,255,0.94)"/>
        <polygon points="32,13 46,27 38,27 38,48 32,48" fill="rgba(255,255,255,0.55)"/>
        """
    elif k in ("conventional", "audit", "governance"):
        glyph = """
        <rect x="18" y="15" width="28" height="34" rx="4" fill="rgba(255,255,255,0.92)"/>
        <polyline points="24,26 29,31 40,21" fill="none" stroke="#07061A" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
        <line x1="23" y1="38" x2="41" y2="38" stroke="#07061A" stroke-width="3" stroke-linecap="round"/>
        """
    elif k in ("scientific", "bsmedtech", "bspharma", "science"):
        glyph = """
        <ellipse cx="32" cy="32" rx="18" ry="7" transform="rotate(30 32 32)" fill="none" stroke="#FFFFFF" stroke-width="2.8"/>
        <ellipse cx="32" cy="32" rx="18" ry="7" transform="rotate(-30 32 32)" fill="none" stroke="#FFFFFF" stroke-width="2.8"/>
        <circle cx="32" cy="32" r="4.8" fill="#FFFFFF"/>
        """
    elif k in ("practical", "bsce", "bsme", "bsee", "tools"):
        glyph = """
        <circle cx="32" cy="32" r="11" fill="none" stroke="#FFFFFF" stroke-width="4"/>
        <circle cx="32" cy="32" r="4" fill="#FFFFFF"/>
        <line x1="32" y1="15" x2="32" y2="21" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
        <line x1="32" y1="43" x2="32" y2="49" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
        <line x1="15" y1="32" x2="21" y2="32" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
        <line x1="43" y1="32" x2="49" y2="32" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
        """
    elif k in ("workplace", "hospitality", "globe"):
        glyph = """
        <circle cx="32" cy="32" r="16" fill="none" stroke="#FFFFFF" stroke-width="3"/>
        <ellipse cx="32" cy="32" rx="8" ry="16" fill="none" stroke="#FFFFFF" stroke-width="2.4"/>
        <line x1="16" y1="32" x2="48" y2="32" stroke="#FFFFFF" stroke-width="2.4"/>
        """
    elif k in ("board", "licensure", "shield"):
        glyph = """
        <path d="M32,14 L46,20 L46,32 C46,41 39,47 32,50 C25,47 18,41 18,32 L18,20 Z" fill="rgba(255,255,255,0.9)"/>
        <polyline points="26,32 30,36 39,27" fill="none" stroke="#07061A" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
        """
    elif k in ("duration", "clock", "timeline"):
        glyph = """
        <circle cx="32" cy="32" r="16" fill="none" stroke="#FFFFFF" stroke-width="3.2"/>
        <polyline points="32,22 32,32 40,36" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
        """
    elif k in ("vision", "trophy", "star"):
        glyph = """
        <polygon points="32,14 37,25 49,26 40,34 42,46 32,40 22,46 24,34 15,26 27,25" fill="rgba(255,255,255,0.94)"/>
        """
    else:
        glyph = """
        <polygon points="32,13 48,22 48,40 32,49 16,40 16,22" fill="none" stroke="#FFFFFF" stroke-width="3.2"/>
        <polygon points="32,20 41,25 41,37 32,42 23,37 23,25" fill="rgba(255,255,255,0.88)"/>
        """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 64 64" style="display:inline-block;vertical-align:middle;flex-shrink:0;">
      <defs>
        <linearGradient id="{uid}_bg" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="{c1}"/>
          <stop offset="100%" stop-color="{c2}"/>
        </linearGradient>
        <linearGradient id="{uid}_rim" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="rgba(255,255,255,0.75)"/>
          <stop offset="100%" stop-color="rgba(255,255,255,0.08)"/>
        </linearGradient>
      </defs>
      <rect x="5" y="8" width="54" height="52" rx="16" fill="rgba(0,0,0,0.55)"/>
      <rect x="4" y="3" width="54" height="53" rx="16" fill="url(#{uid}_bg)" stroke="url(#{uid}_rim)" stroke-width="1.8"/>
      <path d="M12,6 L46,6 C51,6 54,9 54,14 L54,18 C40,12 22,12 8,18 L8,14 C8,9 10,6 12,6 Z" fill="rgba(255,255,255,0.28)"/>
      {glyph}
    </svg>"""


def _hex_to_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

COURSE_PHOTO_URLS = {
    "bsit": "https://images.unsplash.com/photo-1517694712202-14dd9538aa97?auto=format&fit=crop&w=900&q=80",
    "bscs": "https://images.unsplash.com/photo-1555066931-4365d14bab8c?auto=format&fit=crop&w=900&q=80",
    "bsds": "https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=900&q=80",
    "bsce": "https://images.unsplash.com/photo-1503387762-592deb58ef4e?auto=format&fit=crop&w=900&q=80",
    "bsme": "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=900&q=80",
    "bsee": "https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?auto=format&fit=crop&w=900&q=80",
    "bsarch": "https://images.unsplash.com/photo-1487958449943-2429e8be8625?auto=format&fit=crop&w=900&q=80",
    "bsmma": "https://images.unsplash.com/photo-1561070791-2526d30994b5?auto=format&fit=crop&w=900&q=80",
    "bsa": "https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=900&q=80",
    "bsba": "https://images.unsplash.com/photo-1507679799987-c7379587ccf?auto=format&fit=crop&w=900&q=80",
    "bshm": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=900&q=80",
    "bsn": "https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?auto=format&fit=crop&w=900&q=80",
    "bspsy": "https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?auto=format&fit=crop&w=900&q=80",
    "bsed": "https://images.unsplash.com/photo-1524178232363-1fb2b075b655?auto=format&fit=crop&w=900&q=80",
    "bacomm": "https://images.unsplash.com/photo-1478737270239-2f02b77fc618?auto=format&fit=crop&w=900&q=80",
    "bapolsci": "https://images.unsplash.com/photo-1541872703-74c5e44368f9?auto=format&fit=crop&w=900&q=80",
    "bsmedtech": "https://images.unsplash.com/photo-1579154204601-01588f351e67?auto=format&fit=crop&w=900&q=80",
    "bspharma": "https://images.unsplash.com/photo-1587854692152-cbe660dbde88?auto=format&fit=crop&w=900&q=80",
    "bscrim": "https://images.unsplash.com/photo-1589829545856-d10d557cf95f?auto=format&fit=crop&w=900&q=80",
    "bssw": "https://images.unsplash.com/photo-1559027615-cd4628902d4a?auto=format&fit=crop&w=900&q=80",
    "bais": "https://images.unsplash.com/photo-1526304640581-d334cdbbf45e?auto=format&fit=crop&w=900&q=80",
    "bsentrep": "https://images.unsplash.com/photo-1556761175-5973dc0f32e7?auto=format&fit=crop&w=900&q=80",
    "bsca": "https://images.unsplash.com/photo-1578575437130-527eed3abbec?auto=format&fit=crop&w=900&q=80",
    "bsma": "https://images.unsplash.com/photo-1454165804606-c3d57bc86b40?auto=format&fit=crop&w=900&q=80",
    "bsis": "https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=900&q=80",
    "bsemc": "https://images.unsplash.com/photo-1542751371-adc38448a05e?auto=format&fit=crop&w=900&q=80",
    "bscyber": "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&w=900&q=80",
    "bsid": "https://images.unsplash.com/photo-1618221195710-dd6b41faaea6?auto=format&fit=crop&w=900&q=80",
    "bfaind": "https://images.unsplash.com/photo-1581291518857-4e27b48ff24e?auto=format&fit=crop&w=900&q=80",
    "bstm": "https://images.unsplash.com/photo-1436491865332-7a61a109cc05?auto=format&fit=crop&w=900&q=80",
}

def make_course_banner_uri(short_code: str, name: str, cluster: str, c1: str, c2: str, motif: str) -> str:
    """Generates a crisp PNG banner data URI (guaranteed Streamlit-safe, never blocked by SVG sanitization)."""
    import io
    from PIL import Image, ImageDraw
    W, H = 760, 170
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    img = Image.new("RGB", (W, H), (11, 9, 36))
    draw = ImageDraw.Draw(img)
    for x in range(W):
        t = x / float(W)
        r = int(11 * (1 - t * 0.45) + (r1 * (1 - t) + r2 * t) * 0.65)
        g = int(9 * (1 - t * 0.45) + (g1 * (1 - t) + g2 * t) * 0.65)
        b = int(36 * (1 - t * 0.45) + (b1 * (1 - t) + b2 * t) * 0.65)
        draw.line([(x, 0), (x, H)], fill=(min(255, r), min(255, g), min(255, b)))
    draw.ellipse([W - 210, -40, W + 40, 210], outline=(34, 211, 238), width=3)
    draw.ellipse([W - 165, 5, W - 5, 165], outline=(255, 255, 255), width=2)
    draw.rounded_rectangle([24, 22, 138, 50], radius=14, fill=(7, 6, 26), outline=(34, 211, 238), width=2)
    draw.text((38, 30), short_code.upper(), fill=(34, 211, 238))
    draw.text((152, 30), cluster.upper(), fill=(226, 232, 240))
    draw.text((24, 74), name, fill=(255, 255, 255))
    draw.text((24, 114), "CHED Degree Frame  |  Symbolic Slot Inheritance & 8D Aptitude Node", fill=(203, 213, 225))
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")



class Frame:
    """Classical AI Frame Data Structure supporting Slots, Values, Facets, and Upward Inheritance."""
    def __init__(
        self,
        frame_id: str,
        name: str,
        parent: Optional["Frame"] = None,
        slots: Optional[Dict[str, Any]] = None,
        is_leaf: bool = False,
    ):
        self.frame_id = frame_id
        self.name = name
        self.parent = parent
        self.slots: Dict[str, Any] = slots or {}
        self.is_leaf = is_leaf

    def get_slot(self, slot_name: str) -> Tuple[Any, Optional[str]]:
        if slot_name in self.slots:
            return self.slots[slot_name], self.name
        if self.parent is not None:
            return self.parent.get_slot(slot_name)
        return None, None

    def get_inheritance_chain(self) -> List[str]:
        chain = []
        curr: Optional[Frame] = self
        while curr is not None:
            chain.append(curr.name)
            curr = curr.parent
        return list(reversed(chain))

    def resolve_all_slots(self) -> Dict[str, Dict[str, Any]]:
        all_keys = set()
        curr: Optional[Frame] = self
        while curr is not None:
            all_keys.update(curr.slots.keys())
            curr = curr.parent

        resolved = {}
        for k in sorted(all_keys):
            val, source = self.get_slot(k)
            resolved[k] = {
                "value": val,
                "source": source,
                "status": "Own / Overridden Slot" if source == self.name else f"Inherited from {source}",
                "is_inherited": source != self.name,
            }
        return resolved

class FrameKnowledgeBase:
    """3-Tier Hierarchical Frame Knowledge Base: Root -> 5 Cluster Parents -> 14 Course Leaf Frames."""
    def __init__(self):
        self.frames: Dict[str, Frame] = {}
        self._build_hierarchy()

    def _add(self, frame: Frame) -> Frame:
        self.frames[frame.frame_id] = frame
        return frame

    def _build_hierarchy(self):
        root = self._add(Frame(
            frame_id="academic_program",
            name="Academic_Program_Root",
            parent=None,
            slots={
                "country_context": "Philippines (CHED Curriculum)",
                "degree_duration": "4 Years (Undergraduate)",
                "internship_required": "Yes (OJT / Practicum)",
                "licensure_board": "Non-Board (Portfolio / Skills-Based)",
                "tuition_tier": "₱35,000 – ₱75,000 / sem (Private) | Free (SUCs)",
                "study_environment": "Balanced Lecture & Applied Projects",
                "recommended_strands": ["STEM", "ABM", "HUMSS", "TVL", "GAS"],
            },
            is_leaf=False,
        ))

        tech_parent = self._add(Frame(
            frame_id="cluster_tech",
            name="Computing_&_Digital_Systems",
            parent=root,
            slots={
                "core_tools": "Python, SQL, Git, Cloud & Linux Environments",
                "work_setup_outlook": "High Remote / Hybrid & Global Tech Flexibility",
                "tuition_tier": "₱45,000 – ₱85,000 / sem (Lab & Computing Fees)",
                "study_environment": "Coding Labs, Hackathons & Agile Capstones",
                "recommended_strands": ["STEM", "TVL-ICT", "GAS"],
            },
        ))

        eng_parent = self._add(Frame(
            frame_id="cluster_eng",
            name="Engineering_&_Built_Environment",
            parent=root,
            slots={
                "licensure_board": "PRC Board Licensure Exam Required",
                "core_tools": "AutoCAD, MATLAB, Simulation & Lab Instrumentation",
                "work_setup_outlook": "Field Sites, Plants, Labs & Design Studios",
                "study_environment": "Heavy Calculus, Physics & Laboratory Design",
                "recommended_strands": ["STEM", "TVL-IA/HE"],
            },
        ))

        biz_parent = self._add(Frame(
            frame_id="cluster_biz",
            name="Business_Finance_&_Hospitality",
            parent=root,
            slots={
                "core_tools": "Excel Financial Modeling, ERP, CRM & Analytics",
                "work_setup_outlook": "Corporate Offices, Banks, Enterprises & Events",
                "study_environment": "Case Studies, Pitches & Industry Immersion",
                "recommended_strands": ["ABM", "GAS", "TVL-IA/HE"],
            },
        ))

        health_parent = self._add(Frame(
            frame_id="cluster_health",
            name="Health_&_Human_Services",
            parent=root,
            slots={
                "licensure_board": "PRC Board Licensure Exam Required",
                "core_tools": "Clinical Protocols, Assessment Tools & Research",
                "work_setup_outlook": "Hospitals, Schools, Clinics & HR Departments",
                "study_environment": "Clinical Rotations, Practicum & Human Care",
                "recommended_strands": ["STEM", "HUMSS", "GAS"],
            },
        ))

        design_parent = self._add(Frame(
            frame_id="cluster_design",
            name="Creative_Arts_&_Spatial_Design",
            parent=root,
            slots={
                "core_tools": "Adobe Creative Cloud, Figma, Blender / 3D CAD",
                "work_setup_outlook": "Design Studios, Agencies & Global Freelance",
                "study_environment": "Portfolio Critiques, Studio Plates & Production",
                "recommended_strands": ["Arts & Design", "STEM", "TVL-ICT", "GAS"],
            },
        ))

        leaf_specs = [
            {
                "id": "bsit", "short": "BSIT", "emoji": "", "parent": tech_parent,
                "name": "BS Information Technology", "cluster": "Tech & Digital",
                "colors": ("#6D28D9", "#0EA5E9"), "motif": "tech",
                "tagline": "Gumawa, mag-secure, at mag-manage ng websites, apps, cloud, at company networks.",
                "blurb": "Hands-on at practical na tech course. Matututunan mo rito ang programming, networking, cybersecurity, cloud computing, at web/mobile development para sa real-world businesses.",
                "vector": {"analytical": 7, "technical": 10, "creative": 4, "social": 5,
                           "enterprising": 5, "conventional": 6, "scientific": 5, "practical": 8},
                "careers": ["IT Support / SysAd", "Cybersecurity Analyst", "Cloud Engineer",
                            "Full-Stack Developer", "Network Engineer", "IT Project Manager"],
                "salary": "₱22,000 – ₱65,000 / month",
                "subjects": ["Programming 1 & 2", "Data Structures", "Networking", "Information Assurance",
                             "Cloud Computing", "Capstone"],
                "outlook": "Napakataas ng demand — BPO, bangko, telco, at tech startups ay laging naghahanap ng IT.",
            },
            {
                "id": "bscs", "short": "BSCS", "emoji": "", "parent": tech_parent,
                "name": "BS Computer Science", "cluster": "Tech & Digital",
                "colors": ("#4C1D95", "#06B6D4"), "motif": "tech",
                "tagline": "Mag-design ng AI, algorithms, game engines, at complex software systems.",
                "blurb": "Mas malalim sa math, logic, at software science kaysa BSIT. Dito mo pag-aaralan ang Artificial Intelligence, algorithms, compilers, at software architecture.",
                "vector": {"analytical": 10, "technical": 9, "creative": 5, "social": 3,
                           "enterprising": 4, "conventional": 4, "scientific": 8, "practical": 5},
                "careers": ["Software Engineer", "ML / AI Engineer", "Game Developer",
                            "Backend Architect", "Research Engineer", "DevOps Engineer"],
                "salary": "₱28,000 – ₱90,000 / month",
                "subjects": ["Discrete Math", "Algorithms", "Operating Systems", "Automata Theory",
                             "Machine Learning", "Thesis"],
                "outlook": "Malakas ang global demand — AI, fintech, at software product companies ang kumukuha.",
                "extra_slots": {
                    "recommended_strands": ["STEM", "TVL-ICT"],
                },
            },
            {
                "id": "bsds", "short": "BSDS", "emoji": "", "parent": tech_parent,
                "name": "BS Data Science & Analytics", "cluster": "Tech & Digital",
                "colors": ("#0284C7", "#10B981"), "motif": "biz",
                "tagline": "Gawing malinaw na business decisions at predictions ang malalaking data.",
                "blurb": "Pinagsamang statistics, Python programming, at business strategy. Maglilinis ka ng data, gagawa ng predictive AI models, at magpe-present ng insights.",
                "vector": {"analytical": 10, "technical": 8, "creative": 4, "social": 3,
                           "enterprising": 4, "conventional": 8, "scientific": 8, "practical": 4},
                "careers": ["Data Analyst", "Data Scientist", "BI Developer",
                            "ML Ops Specialist", "Quant Analyst", "Analytics Consultant"],
                "salary": "₱30,000 – ₱85,000 / month",
                "subjects": ["Statistics", "Python for Data", "SQL & Databases", "Data Visualisation",
                             "Predictive Modelling", "Capstone"],
                "outlook": "Mabilis lumaki — lahat ng malalaking kumpanya ngayon ay kailangan ng data experts.",
                "extra_slots": {
                    "recommended_strands": ["STEM", "ABM"],
                },
            },
            {
                "id": "bsce", "short": "BSCE", "emoji": "", "parent": eng_parent,
                "name": "BS Civil Engineering", "cluster": "Engineering & Built Environment",
                "colors": ("#B45309", "#EA580C"), "motif": "eng",
                "tagline": "Mag-design at magpatayo ng mga tulay, gusali, kalsada, at imprastraktura.",
                "blurb": "Nakatuon sa structural analysis, mechanics, at construction management. Mula blueprint hanggang aktwal na pagtatayo ng mga gusali at tulay.",
                "vector": {"analytical": 8, "technical": 6, "creative": 4, "social": 4,
                           "enterprising": 4, "conventional": 6, "scientific": 7, "practical": 10},
                "careers": ["Structural Engineer", "Site Engineer", "Quantity Surveyor",
                            "Project Manager", "Transport Planner", "Geotechnical Engineer"],
                "salary": "₱22,000 – ₱60,000 / month",
                "subjects": ["Statics & Dynamics", "Strength of Materials", "Structural Design",
                             "Surveying", "Hydraulics", "Capstone"],
                "outlook": "Matatag — tuloy-tuloy ang construction at infrastructure projects sa bansa.",
            },
            {
                "id": "bsme", "short": "BSME", "emoji": "", "parent": eng_parent,
                "name": "BS Mechanical Engineering", "cluster": "Engineering & Built Environment",
                "colors": ("#9A3412", "#D97706"), "motif": "eng",
                "tagline": "Mag-design ng makina, sasakyan, robotics, HVAC, at power plants.",
                "blurb": "Thermodynamics, machine design, at manufacturing. Gagamit ka ng CAD/CAM at engineering labs para bumuo ng working mechanical systems.",
                "vector": {"analytical": 8, "technical": 7, "creative": 5, "social": 3,
                           "enterprising": 4, "conventional": 5, "scientific": 7, "practical": 10},
                "careers": ["Design Engineer", "Plant Engineer", "HVAC Engineer",
                            "Manufacturing Engineer", "Mechatronics Specialist", "QA Engineer"],
                "salary": "₱22,000 – ₱58,000 / month",
                "subjects": ["Thermodynamics", "Fluid Mechanics", "Machine Design",
                             "Materials Science", "CAD/CAM", "Capstone"],
                "outlook": "Stable — manufacturing, energy, automotive, at logistics ay laging nangangailangan.",
            },
            {
                "id": "bsee", "short": "BSEE", "emoji": "", "parent": eng_parent,
                "name": "BS Electrical & Electronics Engineering", "cluster": "Engineering & Built Environment",
                "colors": ("#1D4ED8", "#F59E0B"), "motif": "eng",
                "tagline": "Power grids, solar energy, circuits, at smart electronics systems.",
                "blurb": "Mula electrical power systems hanggang microprocessors at automation. Malakas sa math, circuit labs, at high-paying licensure career.",
                "vector": {"analytical": 8, "technical": 8, "creative": 3, "social": 3,
                           "enterprising": 4, "conventional": 5, "scientific": 7, "practical": 9},
                "careers": ["Power Engineer", "Electronics Engineer", "Control Systems Engineer",
                            "Embedded Developer", "Telecom Engineer", "Automation Specialist"],
                "salary": "₱24,000 – ₱65,000 / month",
                "subjects": ["Circuit Analysis", "Electromagnetics", "Power Systems",
                             "Microprocessors", "Control Systems", "Capstone"],
                "outlook": "Malakas — renewable energy, semiconductors, at telco expansion.",
            },
            {
                "id": "bsarch", "short": "BS Arch", "emoji": "", "parent": design_parent,
                "name": "BS Architecture", "cluster": "Design & Built Environment",
                "colors": ("#BE185D", "#F97316"), "motif": "design",
                "tagline": "Mag-design ng magaganda, functional, at sustainable na bahay at gusali.",
                "blurb": "Pinagsamang sining at engineering. Mag-i-sketch ka, gagawa ng 3D models, at magde-defend ng architectural plates para sa real-world spaces.",
                "vector": {"analytical": 6, "technical": 5, "creative": 10, "social": 4,
                           "enterprising": 4, "conventional": 5, "scientific": 4, "practical": 8},
                "careers": ["Architect", "Urban Designer", "Interior Architect",
                            "BIM Specialist", "Landscape Architect", "Design Manager"],
                "salary": "₱20,000 – ₱55,000 / month",
                "subjects": ["Architectural Design", "Building Tech", "History of Architecture",
                             "Site Planning", "BIM / CAD", "Thesis"],
                "outlook": "Lumalago — real estate, resorts, at smart townships sa Pilipinas.",
                "extra_slots": {
                    "degree_duration": "5 Years + 2-Year Diversified Apprenticeship",
                    "licensure_board": "PRC Architect Licensure Exam (ALE)",
                    "recommended_strands": ["STEM", "Arts & Design"],
                },
            },
            {
                "id": "bsmma", "short": "BSMMA", "emoji": "", "parent": design_parent,
                "name": "BS Multimedia Arts & Game Design", "cluster": "Design & Creative Tech",
                "colors": ("#9333EA", "#EC4899"), "motif": "design",
                "tagline": "Animation, UI/UX design, film editing, at 3D game development.",
                "blurb": "Studio-based course kung saan portfolio ang bida. Matututunan mo ang graphic design, 3D modeling, motion graphics, video production, at game art.",
                "vector": {"analytical": 5, "technical": 7, "creative": 10, "social": 4,
                           "enterprising": 4, "conventional": 3, "scientific": 3, "practical": 7},
                "careers": ["UI/UX Designer", "Motion Designer", "Game Developer",
                            "3D Artist", "Creative Director", "Video Editor"],
                "salary": "₱20,000 – ₱60,000 / month",
                "subjects": ["Design Fundamentals", "Digital Illustration", "3D Modelling",
                             "Motion Graphics", "Game Design", "Portfolio Thesis"],
                "outlook": "Malakas — malaki ang global freelance at creative outsourcing market para sa Pinoy.",
            },
            {
                "id": "bsa", "short": "BSA", "emoji": "", "parent": biz_parent,
                "name": "BS Accountancy", "cluster": "Business & Finance",
                "colors": ("#0F766E", "#0284C7"), "motif": "biz",
                "tagline": "Financial reporting, auditing, taxation, at pagiging Certified Public Accountant.",
                "blurb": "Isa sa pinaka-prestihiyosong business courses. Hahasain ka sa financial accounting, audit, tax, at business law bilang paghahanda sa CPALE.",
                "vector": {"analytical": 8, "technical": 4, "creative": 2, "social": 4,
                           "enterprising": 5, "conventional": 10, "scientific": 4, "practical": 3},
                "careers": ["CPA", "Audit Associate", "Tax Consultant", "Financial Analyst",
                            "Controller", "Forensic Accountant"],
                "salary": "₱22,000 – ₱70,000 / month",
                "subjects": ["Financial Accounting", "Auditing", "Taxation",
                             "Cost Accounting", "Business Law", "Review"],
                "outlook": "Laging in-demand — bawat kumpanya at bangko ay kailangan ng accountant.",
                "extra_slots": {
                    "licensure_board": "PRC Certified Public Accountant (CPALE)",
                    "recommended_strands": ["ABM"],
                },
            },
            {
                "id": "bsba", "short": "BSBA", "emoji": "", "parent": biz_parent,
                "name": "BS Business Administration", "cluster": "Business & Finance",
                "colors": ("#6D28D9", "#DB2777"), "motif": "biz",
                "tagline": "Mamuno ng teams, mag-launch ng brands, at magpalago ng negosyo.",
                "blurb": "Flexible business degree na may majors sa Marketing, Finance, HR, o Operations. Matututo ka ng strategy, leadership, at entrepreneurship.",
                "vector": {"analytical": 6, "technical": 3, "creative": 5, "social": 7,
                           "enterprising": 10, "conventional": 6, "scientific": 3, "practical": 4},
                "careers": ["Brand Manager", "Sales Lead", "Operations Manager",
                            "HR Business Partner", "Product Manager", "Entrepreneur"],
                "salary": "₱20,000 – ₱60,000 / month",
                "subjects": ["Principles of Management", "Marketing", "Finance",
                             "Organisational Behaviour", "Business Analytics", "Capstone"],
                "outlook": "Malawak — pinaka-flexible na degree para sa corporate at sariling startup.",
            },
            {
                "id": "bshm", "short": "BSHM", "emoji": "", "parent": biz_parent,
                "name": "BS Hospitality Management", "cluster": "Business & Finance",
                "colors": ("#C2410C", "#E11D48"), "motif": "biz",
                "tagline": "Magpatakbo ng hotels, resorts, airlines, cruise lines, at big events.",
                "blurb": "Hands-on service at tourism management. Magro-rotate ka sa front office, culinary/F&B, events management, at international hospitality.",
                "vector": {"analytical": 3, "technical": 3, "creative": 5, "social": 8,
                           "enterprising": 8, "conventional": 5, "scientific": 2, "practical": 6},
                "careers": ["Hotel Manager", "Events Director", "F&B Manager",
                            "Cruise Ship Officer", "Tourism Officer", "Entrepreneur"],
                "salary": "₱18,000 – ₱50,000 / month",
                "subjects": ["Hospitality Management", "Front Office", "Food & Beverage",
                             "Events Management", "Hospitality Marketing", "Internship"],
                "outlook": "Mabilis ang pag-angat — booming ang tourism, resorts, at cruise careers.",
                "extra_slots": {
                    "recommended_strands": ["ABM", "HUMSS", "TVL-IA/HE", "GAS"],
                    "work_setup_outlook": "Hotels, Resorts, Airlines, Cruise Lines & Events",
                },
            },
            {
                "id": "bsn", "short": "BSN", "emoji": "", "parent": health_parent,
                "name": "BS Nursing", "cluster": "Health & Human Services",
                "colors": ("#0369A1", "#0D9488"), "motif": "health",
                "tagline": "Clinical patient care, medical science, at global healthcare career.",
                "blurb": "Intensive hospital duties, anatomy, pharmacology, at patient care — may mataas na demand sa local hospitals at abroad pagkatapos ng PNLE.",
                "vector": {"analytical": 5, "technical": 4, "creative": 3, "social": 10,
                           "enterprising": 3, "conventional": 5, "scientific": 7, "practical": 8},
                "careers": ["Registered Nurse", "ICU Nurse", "Public Health Nurse",
                            "Nurse Educator", "Clinical Instructor", "Overseas RN"],
                "salary": "₱20,000 – ₱55,000 / month (mas mataas abroad)",
                "subjects": ["Anatomy & Physiology", "Pharmacology", "Medical-Surgical Nursing",
                             "Community Health", "Maternal Nursing", "Related Learning"],
                "outlook": "Napakataas — kulang ang nurses sa Pilipinas at sa buong mundo.",
                "extra_slots": {
                    "licensure_board": "PRC Philippine Nurse Licensure Exam (PNLE)",
                    "recommended_strands": ["STEM"],
                },
            },
            {
                "id": "bspsy", "short": "BS Psych", "emoji": "", "parent": health_parent,
                "name": "BS Psychology", "cluster": "Health & Human Services",
                "colors": ("#5B21B6", "#9333EA"), "motif": "health",
                "tagline": "Unawain ang human behavior, mental health, at organizational HR.",
                "blurb": "Pinag-aaralan ang isip, kilos, psychological testing, at research. Magandang stepping stone para sa HR, counseling, psychometrician, o med school.",
                "vector": {"analytical": 6, "technical": 2, "creative": 5, "social": 10,
                           "enterprising": 4, "conventional": 4, "scientific": 8, "practical": 3},
                "careers": ["HR Specialist", "Guidance Counselor", "Research Associate",
                            "Behavioural Analyst", "Psychometrician", "Clinical Psych (grad)"],
                "salary": "₱18,000 – ₱50,000 / month",
                "subjects": ["General Psychology", "Statistics", "Psychological Assessment",
                             "Abnormal Psychology", "Research Methods", "Practicum"],
                "outlook": "Lumalaki — lumalawak ang mental health at corporate HR opportunities.",
                "extra_slots": {
                    "licensure_board": "PRC Psychometrician Board Exam (BLEPP)",
                },
            },
            {
                "id": "bsed", "short": "BSEd", "emoji": "", "parent": health_parent,
                "name": "BS Education", "cluster": "Health & Human Services",
                "colors": ("#15803D", "#0284C7"), "motif": "health",
                "tagline": "Magturo, mag-inspire, at humubog ng susunod na henerasyon.",
                "blurb": "Pumili ng major sa Math, Science, English, o Filipino. Matututo ka ng modern teaching strategies, curriculum design, at educational technology.",
                "vector": {"analytical": 6, "technical": 3, "creative": 6, "social": 10,
                           "enterprising": 4, "conventional": 5, "scientific": 5, "practical": 4},
                "careers": ["Teacher", "Curriculum Developer", "Instructional Designer",
                            "EdTech Specialist", "School Administrator", "Tutor / Coach"],
                "salary": "₱18,000 – ₱45,000 / month",
                "subjects": ["Foundations of Education", "Child & Adolescent Development",
                             "Assessment of Learning", "Curriculum Design", "Teaching Demo", "Practicum"],
                "outlook": "Matatag — laging kailangan ng guro sa public/private schools at EdTech.",
                "extra_slots": {
                    "licensure_board": "PRC Licensure Exam for Professional Teachers (LET)",
                },
            },
            {
                "id": "bacomm", "short": "BA Comm", "emoji": "", "parent": design_parent,
                "name": "BA Communication & Media Studies", "cluster": "Media, Law & Social Sciences",
                "colors": ("#DB2777", "#7C3AED"), "motif": "design",
                "tagline": "Journalism, broadcasting, public relations, digital media, at strategic communication.",
                "blurb": "Para sa magaling magsulat, magsalita, mag-host, at mag-manage ng public campaigns. Ideal para sa HUMSS students na gusto ng Non-Board media, PR, corporate comms, o pre-law track.",
                "vector": {"analytical": 5, "technical": 4, "creative": 9, "social": 9,
                           "enterprising": 7, "conventional": 4, "scientific": 3, "practical": 5},
                "careers": ["Public Relations Specialist", "Broadcast Journalist", "Content & Brand Strategist",
                            "Corporate Communications Officer", "Media Producer", "Pre-Law / Policy Writer"],
                "salary": "₱20,000 – ₱58,000 / month",
                "subjects": ["Media Writing & Journalism", "Public Speaking & Rhetoric", "Broadcast Production",
                             "Public Relations Campaigns", "Digital Media Ethics", "Thesis"],
                "outlook": "Malakas — digital media, corporate PR, advertising agencies, at broadcast networks.",
                "extra_slots": {
                    "licensure_board": "Non-Board (Portfolio / Media & Pre-Law Track)",
                    "recommended_strands": ["HUMSS", "Arts & Design", "GAS"],
                    "work_setup_outlook": "Media Networks, PR Agencies, Corporate Comms & Studios",
                },
            },
            {
                "id": "bapolsci", "short": "BA PolSci", "emoji": "", "parent": health_parent,
                "name": "BA Political Science & Governance", "cluster": "Media, Law & Social Sciences",
                "colors": ("#1E3A8A", "#7C3AED"), "motif": "biz",
                "tagline": "Pre-law, public policy, diplomacy, governance, at legal research.",
                "blurb": "Pinag-aaralan ang batas, konstitusyon, international relations, at public administration. Pinakasikat na pre-law at civil service degree para sa HUMSS students.",
                "vector": {"analytical": 7, "technical": 2, "creative": 4, "social": 9,
                           "enterprising": 8, "conventional": 6, "scientific": 4, "practical": 3},
                "careers": ["Law Student / Future Lawyer", "Policy Analyst", "Diplomat / Foreign Service",
                            "Legislative Researcher", "Public Affairs Manager", "Civil Service Officer"],
                "salary": "₱20,000 – ₱65,000 / month",
                "subjects": ["Philippine Constitution", "Political Theory", "International Relations",
                             "Public Administration", "Legal Research", "Thesis"],
                "outlook": "Matatag — gobyerno, NGOs, embassies, corporate legal/compliance, at law school.",
                "extra_slots": {
                    "licensure_board": "Non-Board (Pre-Law / Civil Service Eligibility)",
                    "recommended_strands": ["HUMSS", "ABM", "GAS"],
                    "core_tools": "Legal Databases, Policy Frameworks, Qualitative & Quantitative Research",
                    "work_setup_outlook": "Law Firms, Government Agencies, Embassies, NGOs & Corporate Affairs",
                },
            },
            {
                "id": "bsmedtech", "short": "BSMT", "emoji": "", "parent": health_parent,
                "name": "BS Medical Technology / Lab Science", "cluster": "Health & Human Services",
                "colors": ("#0284C7", "#14B8A6"), "motif": "health",
                "tagline": "Clinical laboratory diagnostics, hematology, microbiology, at medical pathology.",
                "blurb": "Para sa mahilig sa biology, chemistry, at laboratory diagnostics. Pinag-aaralan ang blood banking, clinical microscopy, at infectious diseases bilang paghahanda sa MedTech Board Exam at med school.",
                "vector": {"analytical": 8, "technical": 6, "creative": 2, "social": 6,
                           "enterprising": 3, "conventional": 7, "scientific": 10, "practical": 8},
                "careers": ["Registered Medical Technologist", "Clinical Lab Scientist", "Histopathologist Tech",
                            "Blood Bank Specialist", "Research Scientist", "Pre-Med Track"],
                "salary": "₱20,000 – ₱55,000 / month (mas mataas abroad)",
                "subjects": ["Clinical Chemistry", "Hematology", "Medical Microbiology",
                             "Blood Banking", "Clinical Microscopy", "Hospital Internship"],
                "outlook": "Napakataas — diagnostic labs, ospital, at overseas healthcare centers.",
                "extra_slots": {
                    "licensure_board": "PRC Medical Technologist Licensure Exam (MTLE)",
                    "recommended_strands": ["STEM"],
                },
            },
            {
                "id": "bspharma", "short": "BS Pharma", "emoji": "", "parent": health_parent,
                "name": "BS Pharmacy", "cluster": "Health & Human Services",
                "colors": ("#0D9488", "#2563EB"), "motif": "health",
                "tagline": "Pharmaceutical chemistry, drug formulation, clinical pharmacology, at regulatory affairs.",
                "blurb": "Eksperto sa gamot, pharmacokinetics, compounding, at patient medication safety. Pwede sa hospital pharmacy, pharma manufacturing, regulatory, o med school.",
                "vector": {"analytical": 8, "technical": 5, "creative": 2, "social": 7,
                           "enterprising": 5, "conventional": 8, "scientific": 10, "practical": 7},
                "careers": ["Registered Pharmacist", "Clinical Pharmacist", "Regulatory Affairs Officer",
                            "R&D Formulation Scientist", "Medical Science Liaison", "Pre-Med Track"],
                "salary": "₱22,000 – ₱60,000 / month",
                "subjects": ["Pharmaceutical Chemistry", "Pharmacology", "Pharmaceutics",
                             "Pharmacognosy", "Clinical Pharmacy", "Practicum"],
                "outlook": "Matatag — retail chains, hospitals, at multinational pharmaceutical firms.",
                "extra_slots": {
                    "licensure_board": "PRC Pharmacist Licensure Exam (PhLE)",
                    "recommended_strands": ["STEM"],
                },
            },
            {
                "id": "bscrim", "short": "BS Crim", "emoji": "", "parent": health_parent,
                "name": "BS Criminology", "cluster": "Media, Law & Social Sciences",
                "colors": ("#1E40AF", "#0F172A"), "motif": "eng",
                "tagline": "Forensic science, criminal law, law enforcement, at public safety administration.",
                "blurb": "Pinagsamang criminal justice, forensic investigation, defensive tactics, at legal procedures para sa mga gustong maglingkod sa law enforcement, NBI, BJMP, BFP, o forensic labs.",
                "vector": {"analytical": 6, "technical": 5, "creative": 2, "social": 8,
                           "enterprising": 6, "conventional": 7, "scientific": 6, "practical": 9},
                "careers": ["Registered Criminologist", "Forensic Investigator", "Police / NBI Officer",
                            "Corrections & Fire Officer", "Corporate Security Lead", "Pre-Law Track"],
                "salary": "₱25,000 – ₱65,000 / month",
                "subjects": ["Criminal Law & Jurisprudence", "Forensic Chemistry & Ballistics", "Crime Detection",
                             "Correctional Administration", "Law Enforcement Ops", "Practicum"],
                "outlook": "Malakas — uniformed services, forensic investigation, at corporate security.",
                "extra_slots": {
                    "licensure_board": "PRC Criminologist Licensure Exam (CLE)",
                    "recommended_strands": ["HUMSS", "TVL-IA/HE", "GAS"],
                },
            },
            {
                "id": "bssw", "short": "BSSW", "emoji": "", "parent": health_parent,
                "name": "BS Social Work", "cluster": "Media, Law & Social Sciences",
                "colors": ("#059669", "#0284C7"), "motif": "health",
                "tagline": "Community organizing, social welfare policy, child protection, at humanitarian advocacy.",
                "blurb": "Para sa HUMSS students na may pusong tumulong sa komunidad. Hahasain ka sa case management, social policy, counseling, at NGO/DSWD program leadership.",
                "vector": {"analytical": 5, "technical": 2, "creative": 5, "social": 10,
                           "enterprising": 6, "conventional": 6, "scientific": 5, "practical": 6},
                "careers": ["Registered Social Worker", "DSWD Welfare Officer", "NGO Program Manager",
                            "Medical / Hospital Social Worker", "Child Protection Specialist", "CSR Lead"],
                "salary": "₱20,000 – ₱52,000 / month",
                "subjects": ["Social Welfare Policies", "Human Behavior & Social Env", "Casework & Groupwork",
                             "Community Organizing", "Social Work Research", "Field Instruction"],
                "outlook": "Matatag — DSWD, LGUs, hospitals, UN agencies, at international NGOs.",
                "extra_slots": {
                    "licensure_board": "PRC Social Worker Licensure Exam (SWLE)",
                    "recommended_strands": ["HUMSS", "GAS"],
                },
            },
            {
                "id": "bais", "short": "BA IS", "emoji": "", "parent": health_parent,
                "name": "BA International Studies & Diplomacy", "cluster": "Media, Law & Social Sciences",
                "colors": ("#312E81", "#0EA5E9"), "motif": "biz",
                "tagline": "Global politics, foreign service, international trade, at cross-cultural diplomacy.",
                "blurb": "Nakatuon sa foreign policy, ASEAN/UN relations, global economics, at diplomacy. Ideal na pre-law at foreign service degree para sa HUMSS at ABM students.",
                "vector": {"analytical": 7, "technical": 3, "creative": 5, "social": 9,
                           "enterprising": 8, "conventional": 5, "scientific": 3, "practical": 3},
                "careers": ["Foreign Service / Diplomat", "International Trade Analyst", "Policy Researcher",
                            "Global NGO Coordinator", "Corporate Public Affairs", "Law Student / Pre-Law"],
                "salary": "₱22,000 – ₱68,000 / month",
                "subjects": ["International Relations", "Diplomatic Practice", "Global Political Economy",
                             "Foreign Language", "ASEAN & Asian Studies", "Thesis"],
                "outlook": "Lumalago — DFA, embassies, multinational firms, at international organizations.",
                "extra_slots": {
                    "licensure_board": "Non-Board (Foreign Service Exam / Pre-Law Track)",
                    "recommended_strands": ["HUMSS", "ABM", "GAS"],
                },
            },
            {
                "id": "bsentrep", "short": "BS Entrep", "emoji": "", "parent": biz_parent,
                "name": "BS Entrepreneurship", "cluster": "Business & Finance",
                "colors": ("#D97706", "#DC2626"), "motif": "biz",
                "tagline": "Startup incubation, business model validation, franchising, at venture scaling.",
                "blurb": "Hands-on startup degree kung saan magtatayo at magpapatakbo ka ng totoong negosyo bago pa mag-graduate. Para sa ABM at TVL students na gustong maging founder.",
                "vector": {"analytical": 6, "technical": 4, "creative": 7, "social": 8,
                           "enterprising": 10, "conventional": 6, "scientific": 2, "practical": 7},
                "careers": ["Startup Founder", "Business Development Lead", "Franchise Manager",
                            "E-Commerce Director", "Product & Growth Manager", "SME Consultant"],
                "salary": "₱22,000 – ₱80,000+ / month (variable equity/profit)",
                "subjects": ["Opportunity Seeking", "Business Plan Preparation", "Startup Operations",
                             "Digital Commerce", "Venture Finance", "Business Implementation"],
                "outlook": "Malakas — Philippine startup ecosystem, e-commerce, at MSME expansion.",
                "extra_slots": {
                    "recommended_strands": ["ABM", "TVL-IA/HE", "GAS"],
                },
            },
            {
                "id": "bsca", "short": "BSCA", "emoji": "", "parent": biz_parent,
                "name": "BS Customs Administration", "cluster": "Business & Finance",
                "colors": ("#0369A1", "#1E3A8A"), "motif": "biz",
                "tagline": "International trade compliance, tariff & customs laws, at global supply chain.",
                "blurb": "Pinag-aaralan ang import/export logistics, tariff classification, customs valuation, at trade agreements bilang paghahanda sa Customs Broker Licensure Exam.",
                "vector": {"analytical": 7, "technical": 4, "creative": 2, "social": 5,
                           "enterprising": 7, "conventional": 10, "scientific": 2, "practical": 5},
                "careers": ["Licensed Customs Broker", "Import/Export Compliance Officer", "Freight & Logistics Manager",
                            "Port Operations Specialist", "Supply Chain Analyst", "Trade Consultant"],
                "salary": "₱22,000 – ₱65,000 / month",
                "subjects": ["Tariff & Customs Laws", "Customs Valuation", "International Trade & Logistics",
                             "Freight Forwarding", "Supply Chain Management", "Practicum"],
                "outlook": "Matatag — ports, shipping lines, multinational logistics, at Bureau of Customs.",
                "extra_slots": {
                    "licensure_board": "PRC Customs Broker Licensure Exam (CBLE)",
                    "recommended_strands": ["ABM", "GAS"],
                },
            },
            {
                "id": "bsma", "short": "BSMA", "emoji": "", "parent": biz_parent,
                "name": "BS Management Accounting", "cluster": "Business & Finance",
                "colors": ("#047857", "#0EA5E9"), "motif": "biz",
                "tagline": "Strategic cost management, corporate budgeting, financial analytics, at CMA track.",
                "blurb": "Sister course ng BS Accountancy na nakatuon sa internal corporate strategy, financial planning, budgeting, at Certified Management Accountant (CMA) certification.",
                "vector": {"analytical": 8, "technical": 5, "creative": 3, "social": 5,
                           "enterprising": 7, "conventional": 9, "scientific": 3, "practical": 4},
                "careers": ["Management Accountant (CMA)", "Financial Planning & Analysis (FP&A)", "Cost Analyst",
                            "Treasury & Risk Officer", "Internal Auditor", "Business Controller"],
                "salary": "₱22,000 – ₱68,000 / month",
                "subjects": ["Strategic Cost Management", "Financial Markets", "Managerial Economics",
                             "ERP Accounting Systems", "Corporate Governance", "Internship"],
                "outlook": "Malakas — shared services, BPO finance hubs, at corporate headquarters.",
                "extra_slots": {
                    "licensure_board": "Non-Board (Global CMA / CIA Certification Track)",
                    "recommended_strands": ["ABM", "GAS"],
                },
            },
            {
                "id": "bsis", "short": "BSIS", "emoji": "", "parent": tech_parent,
                "name": "BS Information Systems", "cluster": "Tech & Digital",
                "colors": ("#4F46E5", "#06B6D4"), "motif": "tech",
                "tagline": "Tulay sa pagitan ng business strategy, ERP enterprise systems, at software solutions.",
                "blurb": "Pinagsamang IT systems analysis at business process management. Ideal para sa TVL-ICT at ABM students na gustong mag-design ng enterprise software at digital transformation.",
                "vector": {"analytical": 8, "technical": 8, "creative": 4, "social": 6,
                           "enterprising": 7, "conventional": 7, "scientific": 4, "practical": 6},
                "careers": ["Systems Analyst", "ERP / SAP Consultant", "IT Business Analyst",
                            "Product Owner", "Solutions Architect", "Digital Transformation Lead"],
                "salary": "₱24,000 – ₱75,000 / month",
                "subjects": ["Systems Analysis & Design", "Enterprise Architecture", "Database Management",
                             "Business Process Modeling", "IT Project Management", "Capstone"],
                "outlook": "Napakataas — banks, telcos, consulting firms, at enterprise tech.",
                "extra_slots": {
                    "recommended_strands": ["TVL-ICT", "ABM", "STEM", "GAS"],
                },
            },
            {
                "id": "bsemc", "short": "BSEMC", "emoji": "", "parent": tech_parent,
                "name": "BS Entertainment & Multimedia Computing", "cluster": "Tech & Digital",
                "colors": ("#7C3AED", "#EC4899"), "motif": "design",
                "tagline": "Game programming, 3D animation pipelines, interactive simulation, at XR/VR development.",
                "blurb": "CHED tech degree para sa game development at digital animation. Pinagsasama ang C++/C# game engines, computer graphics, at 3D character rigging.",
                "vector": {"analytical": 7, "technical": 9, "creative": 9, "social": 4,
                           "enterprising": 4, "conventional": 3, "scientific": 5, "practical": 7},
                "careers": ["Game Programmer", "Technical Artist", "3D Animator",
                            "AR/VR Developer", "Gameplay Designer", "Simulation Engineer"],
                "salary": "₱22,000 – ₱70,000 / month",
                "subjects": ["Game Programming 1 & 2", "3D Modeling & Rigging", "Computer Graphics",
                             "Physics for Games", "AI in Games", "Game Capstone"],
                "outlook": "Lumalaki — game studios, interactive media, at global remote game dev.",
                "extra_slots": {
                    "recommended_strands": ["TVL-ICT", "Arts & Design", "STEM"],
                },
            },
            {
                "id": "bscyber", "short": "BS Cyber", "emoji": "", "parent": tech_parent,
                "name": "BS Cybersecurity & Digital Forensics", "cluster": "Tech & Digital",
                "colors": ("#0F172A", "#06B6D4"), "motif": "tech",
                "tagline": "Ethical hacking, network defense, SOC operations, at digital incident response.",
                "blurb": "Specialized computing track sa penetration testing, cryptography, cloud security, at cyber threat intelligence para protektahan ang banks at critical infrastructure.",
                "vector": {"analytical": 9, "technical": 10, "creative": 3, "social": 3,
                           "enterprising": 4, "conventional": 6, "scientific": 6, "practical": 8},
                "careers": ["Penetration Tester / Ethical Hacker", "SOC Analyst", "Security Engineer",
                            "Digital Forensics Investigator", "Cloud Security Architect", "GRC Specialist"],
                "salary": "₱28,000 – ₱95,000 / month",
                "subjects": ["Ethical Hacking", "Network Security", "Cryptography",
                             "Digital Forensics", "Cloud & App Security", "Capstone"],
                "outlook": "Napakataas — matinding kakulangan sa cybersecurity engineers sa buong mundo.",
                "extra_slots": {
                    "recommended_strands": ["TVL-ICT", "STEM"],
                },
            },
            {
                "id": "bsid", "short": "BSID", "emoji": "", "parent": design_parent,
                "name": "BS Interior Design", "cluster": "Design & Built Environment",
                "colors": ("#DB2777", "#F59E0B"), "motif": "design",
                "tagline": "Spatial planning, lighting design, furniture prototyping, at interior architecture.",
                "blurb": "Pinagsamang aesthetics, ergonomics, materials technology, at CAD/3D rendering para sa residential, commercial, at hospitality spaces.",
                "vector": {"analytical": 5, "technical": 5, "creative": 10, "social": 6,
                           "enterprising": 6, "conventional": 5, "scientific": 3, "practical": 8},
                "careers": ["Licensed Interior Designer", "Spatial & Retail Designer", "Set & Production Designer",
                            "Furniture Designer", "3D Visualization Specialist", "Design Consultant"],
                "salary": "₱20,000 – ₱60,000 / month",
                "subjects": ["Interior Design Studio", "Color & Lighting Theory", "Furniture & Millwork",
                             "Building Utilities", "3D CAD Rendering", "Thesis"],
                "outlook": "High demand — residential condos, hotels, retail spaces, and design-build firms.",
                "extra_slots": {
                    "licensure_board": "PRC Interior Designer Licensure Exam (IDLE)",
                    "recommended_strands": ["Arts & Design", "TVL-IA/HE", "STEM"],
                },
            },
            {
                "id": "bfaind", "short": "BFA Ind", "emoji": "", "parent": design_parent,
                "name": "BFA Industrial & Product Design", "cluster": "Design & Creative Tech",
                "colors": ("#EA580C", "#7C3AED"), "motif": "design",
                "tagline": "Consumer product design, ergonomics, 3D printing, at physical prototyping.",
                "blurb": "Designs everyday physical products—from gadgets and packaging to furniture and appliances using CAD and prototyping.",
                "vector": {"analytical": 6, "technical": 7, "creative": 10, "social": 4,
                           "enterprising": 5, "conventional": 4, "scientific": 4, "practical": 9},
                "careers": ["Industrial / Product Designer", "Packaging Designer", "Hardware UX Prototyper",
                            "Furniture & Craft Innovator", "CAD Modeler", "Design Strategist"],
                "salary": "₱20,000 – ₱58,000 / month",
                "subjects": ["Product Form & Ergonomics", "Materials & Manufacturing", "3D CAD & Prototyping",
                             "Sustainable Design", "Model Making", "Design Thesis"],
                "outlook": "Growing demand — product manufacturing, furniture design, and hardware startups.",
                "extra_slots": {
                    "recommended_strands": ["Arts & Design", "TVL-IA/HE", "STEM"],
                },
            },
            {
                "id": "bstm", "short": "BSTM", "emoji": "", "parent": biz_parent,
                "name": "BS Tourism Management", "cluster": "Business & Finance",
                "colors": ("#0284C7", "#EC4899"), "motif": "biz",
                "tagline": "Airline operations, tour planning, destination management, at MICE events.",
                "blurb": "For students interested in travel, culture, customer service, and global tourism operations—from airlines to resorts and events.",
                "vector": {"analytical": 4, "technical": 3, "creative": 6, "social": 9,
                           "enterprising": 8, "conventional": 5, "scientific": 2, "practical": 5},
                "careers": ["Flight Attendant / Airline Ops", "Travel & Tour Manager", "MICE Events Planner",
                            "Tourism Promotions Officer", "Cruise & Resort Specialist", "Destination Marketer"],
                "salary": "₱18,000 – ₱55,000 / month",
                "subjects": ["Global Tourism Geography", "Airline & Travel Ops", "MICE Management",
                             "Sustainable Tourism", "Foreign Language", "Practicum"],
                "outlook": "Fast-growing demand — domestic and international airlines, resorts, and events.",
                "extra_slots": {
                    "recommended_strands": ["ABM", "HUMSS", "TVL-IA/HE", "GAS"],
                    "work_setup_outlook": "Airlines, Travel Agencies, Resorts, Cruise Lines & Tourism Boards",
                },
            },
        ]

        for spec in leaf_specs:
            banner_uri = make_course_banner_uri(
                spec["short"], spec["name"], spec["cluster"],
                spec["colors"][0], spec["colors"][1], spec["motif"]
            )
            slots = {
                "short_code": spec["short"],
                "emoji": spec["emoji"],
                "cluster": spec["cluster"],
                "tagline": spec["tagline"],
                "blurb": spec["blurb"],
                "banner_uri": banner_uri,
                "photo_url": COURSE_PHOTO_URLS.get(spec["id"], banner_uri),
                "accent_colors": spec["colors"],
                "aptitude_vector": spec["vector"],
                "career_roles": spec["careers"],
                "salary_bracket_php": spec["salary"],
                "core_subjects": spec["subjects"],
                "industry_outlook": spec["outlook"],
            }
            if "extra_slots"in spec:
                slots.update(spec["extra_slots"])

            self._add(Frame(
                frame_id=spec["id"],
                name=spec["name"],
                parent=spec["parent"],
                slots=slots,
                is_leaf=True,
            ))

    def get_frame(self, frame_id: str) -> Optional[Frame]:
        return self.frames.get(frame_id)

    def get_leaf_frames(self) -> List[Frame]:
        return [f for f in self.frames.values() if f.is_leaf]

    def stats(self) -> Dict[str, int]:
        total_frames = len(self.frames)
        leaf_count = len(self.get_leaf_frames())
        parent_count = total_frames - leaf_count
        total_slots = sum(len(f.slots) for f in self.frames.values())
        return {
            "total_frames": total_frames,
            "parent_frames": parent_count,
            "leaf_frames": leaf_count,
            "defined_slots": total_slots,
        }



def normalize_to_100(vec: dict) -> dict:
    vals = list(vec.values())
    lo, hi = min(vals), max(vals)
    if hi - lo < 1e-9:
        return {k: 50.0 for k in vec}
    return {k: 100.0 * (v - lo) / (hi - lo) for k, v in vec.items()}


def mycin_combine_cf(cf1: float, cf2: float) -> float:
    """Classical MYCIN Certainty Factor Combination Function for CF in [-1.0, +1.0]."""
    if cf1 > 0 and cf2 > 0:
        return cf1 + cf2 * (1.0 - cf1)
    if cf1 < 0 and cf2 < 0:
        return cf1 + cf2 * (1.0 + cf1)
    denom = 1.0 - min(abs(cf1), abs(cf2))
    if denom < 1e-9:
        return 0.0
    return (cf1 + cf2) / denom


class FrameInferenceEngine:
    """
    Hybrid Symbolic Frame + Forward-Chaining Production Rule Inference Engine.
    Combines:
      1. 8-Dimensional Euclidean/Gaussian Aptitude Vector Similarity
      2. Forward-Chaining IF-THEN Production Rules with Explicit Rule IDs
      3. MYCIN Certainty Factor (CF) Accumulation in [-1.0, +1.0]
      4. Upward Frame Slot Inheritance & Conflict Resolution
      5. Counterfactual Course-vs-Course Explanation ("Why Course A over Course B?")
    """
    def __init__(self, kb: FrameKnowledgeBase):
        self.kb = kb

    def build_student_frame(self, answers: dict, questions: list) -> Frame:
        raw = {k: 0.2 for k in DIM_KEYS}
        asserted_slots: Dict[str, Any] = {}

        for q in questions:
            if q["id"] not in answers:
                continue
            idx = answers[q["id"]]
            if idx < 0 or idx >= len(q["choices"]):
                idx = 0
            chosen = q["choices"][idx]
            for k, w in chosen["weights"].items():
                raw[k] += w
            if "slot_assert" in chosen:
                sk, sv = chosen["slot_assert"]
                asserted_slots[sk] = sv

        profile_vec = normalize_to_100(raw)
        top_dims = sorted(DIM_KEYS, key=lambda k: profile_vec[k], reverse=True)[:3]

        slots = {
            "aptitude_signature": profile_vec,
            "dominant_strengths": [DIM_LABELS[k] for k in top_dims],
            "answered_stages": len(asserted_slots),
        }
        slots.update(asserted_slots)

        return Frame(
            frame_id="student_instance_01",
            name="Student_Profile_Frame",
            parent=None,
            slots=slots,
            is_leaf=False,
        )

    def infer(self, student_frame: Frame) -> List[Dict[str, Any]]:
        profile = student_frame.slots["aptitude_signature"]
        u = np.array([profile[k] for k in DIM_KEYS], dtype=float) / 100.0

        user_strand = student_frame.slots.get("shs_strand")
        user_lic_pref = student_frame.slots.get("licensure_pref", "Flexible")
        user_dur_pref = student_frame.slots.get("duration_pref", "4 Years Standard")
        user_interest = student_frame.slots.get("primary_interest", "")
        user_math = student_frame.slots.get("math_level", "")
        user_tools = student_frame.slots.get("preferred_tools", "")
        user_setting = student_frame.slots.get("work_setting", "")
        user_vision = student_frame.slots.get("career_vision", "")

        domain_rules = [
            ("R-INT", "primary_interest", user_interest, {
                "Software & Systems": {"bsit", "bscs", "bsds", "bsis", "bscyber", "bsemc"},
                "Quantitative & Data": {"bsds", "bsa", "bsma", "bscs", "bsca"},
                "Visual & Spatial Design": {"bsmma", "bsarch", "bacomm", "bsid", "bfaind", "bsemc"},
                "Hardware & Construction": {"bsce", "bsme", "bsee", "bfaind", "bsid"},
                "Health & Behavioral Care": {"bsn", "bspsy", "bsmedtech", "bspharma", "bssw"},
                "Leadership & Enterprise": {"bsba", "bshm", "bapolsci", "bsentrep", "bsca", "bstm", "bais"},
                "Teaching & Communication": {"bsed", "bacomm", "bspsy", "bapolsci", "bssw", "bais", "bstm"},
            }, 8.5, 0.42, "Interest Alignment"),
            ("R-MTH", "math_level", user_math, {
                "Advanced Calculus & Physics": {"bsce", "bsme", "bsee"},
                "Discrete Math & Algorithms": {"bscs", "bsds", "bsit", "bscyber", "bsemc"},
                "Statistics & Probability": {"bsds", "bspsy", "bsa", "bsma", "bsmedtech", "bspharma"},
                "Accounting & Financial Math": {"bsa", "bsba", "bsma", "bsca", "bsentrep"},
                "Applied Computing Logic": {"bsit", "bsmma", "bsis", "bsemc", "bscyber"},
                "Basic / Applied": {"bacomm", "bsed", "bspsy", "bshm", "bsn", "bapolsci", "bscrim", "bssw", "bais", "bstm", "bsid", "bfaind"},
            }, 6.5, 0.32, "Quantitative Rigor Match"),
            ("R-TLS", "preferred_tools", user_tools, {
                "Computing & Cloud Stack": {"bsit", "bscs", "bsds", "bsis", "bscyber", "bsemc"},
                "Engineering CAD & Lab Gear": {"bsce", "bsme", "bsee", "bsarch", "bsid", "bfaind"},
                "Creative & 3D Studio Suite": {"bsmma", "bsarch", "bacomm", "bsemc", "bsid", "bfaind"},
                "Clinical & Medical Protocols": {"bsn", "bspsy", "bsmedtech", "bspharma"},
                "Financial & ERP Systems": {"bsa", "bsba", "bsma", "bsca", "bsis"},
                "Business & Growth Suite": {"bsba", "bshm", "bacomm", "bsentrep", "bstm", "bsca"},
                "Educational & Psych Assessment": {"bsed", "bspsy", "bapolsci", "bssw", "bscrim", "bais"},
            }, 7.0, 0.35, "Tool & Environment Match"),
            ("R-WRK", "work_setting", user_setting, {
                "Remote / Global Tech": {"bsit", "bscs", "bsds", "bsmma", "bsis", "bscyber", "bsemc"},
                "Field Sites, Plants & Studios": {"bsce", "bsme", "bsee", "bsarch", "bsid", "bfaind", "bsca"},
                "Hospitals & Clinical Care": {"bsn", "bspsy", "bsmedtech", "bspharma", "bssw"},
                "Academe, HR & Counseling": {"bsed", "bspsy", "bapolsci", "bssw", "bais"},
                "Corporate & Finance": {"bsa", "bsba", "bsds", "bapolsci", "bsma", "bsentrep", "bsca", "bsis"},
                "Hospitality & Tourism": {"bshm", "bstm", "bsba", "bsentrep"},
                "Creative & Design Studios": {"bsmma", "bsarch", "bacomm", "bsid", "bfaind", "bsemc"},
            }, 11.5, 0.52, "Workplace Environment Match"),
            ("R-VIS", "career_vision", user_vision, {
                "Tech & AI Innovation": {"bscs", "bsit", "bsds", "bsis", "bscyber", "bsemc"},
                "Infrastructure & Engineering": {"bsce", "bsme", "bsee", "bsarch", "bsid", "bfaind"},
                "Healthcare & Human Dev": {"bsn", "bspsy", "bsed", "bapolsci", "bsmedtech", "bspharma", "bssw", "bscrim"},
                "Business & Finance Leadership": {"bsa", "bsba", "bshm", "bsentrep", "bsma", "bsca", "bstm"},
                "Creative & Spatial Mastery": {"bsarch", "bsmma", "bacomm", "bsid", "bfaind", "bsemc"},
                "Research & Data Discovery": {"bsds", "bspsy", "bscs", "bapolsci", "bsmedtech", "bspharma", "bais"},
            }, 8.5, 0.42, "Career Vision Alignment"),
        ]

        results = []
        for frame in self.kb.get_leaf_frames():
            raw_vec, _ = frame.get_slot("aptitude_vector")
            tv = normalize_to_100(raw_vec)
            v = np.array([tv[k] for k in DIM_KEYS], dtype=float) / 100.0

            dist = float(np.linalg.norm(u - v))
            base_match = 100.0 * math.exp(-((dist / 1.55) ** 2))

            cf = max(-0.4, min(0.75, (base_match - 50.0) / 65.0))
            rule_bonus = 0.0
            reasoning_trace: List[str] = []
            fired_rules: List[Dict[str, Any]] = [
                {
                    "rule_id": "R-VEC-8D",
                    "condition": "IF 8D Student Aptitude Vector ~ Course Frame Vector",
                    "action": f"Base Similarity = {base_match:.1f}% (Euclidean d = {dist:.3f})",
                    "cf_delta": round(cf, 3),
                    "score_delta": round(base_match, 1),
                }
            ]

            rec_strands, strand_src = frame.get_slot("recommended_strands")
            if user_strand and rec_strands:
                if user_strand == "GAS":
                    rule_bonus += 3.0
                    cf = mycin_combine_cf(cf, 0.22)
                    reasoning_trace.append(
                        f"[PASS +3.0% | CF +0.22] GAS Strand Match: Bagay sa General Academic Strand (GAS) ang course na ito."
                    )
                    fired_rules.append({
                        "rule_id": "R-STRAND-GAS",
                        "condition": "IF shs_strand == 'GAS'",
                        "action": f"Assert general eligibility for {frame.name}",
                        "cf_delta": 0.22,
                        "score_delta": 3.0,
                    })
                elif user_strand in rec_strands:
                    rule_bonus += 10.0
                    cf = mycin_combine_cf(cf, 0.55)
                    reasoning_trace.append(
                        f"[PASS +10.0% | CF +0.55] Direct SHS Strand Match: Swak ang SHS strand mong '{user_strand}' (Recommended: {', '.join(rec_strands)})."
                    )
                    fired_rules.append({
                        "rule_id": "R-STRAND-MATCH",
                        "condition": f"IF shs_strand ('{user_strand}') IN recommended_strands",
                        "action": f"Boost confidence for {frame.name} (Inherited from {strand_src})",
                        "cf_delta": 0.55,
                        "score_delta": 10.0,
                    })
                else:
                    rule_bonus -= 12.0
                    cf = mycin_combine_cf(cf, -0.45)
                    reasoning_trace.append(
                        f"[PENALTY -12.0% | CF -0.45] Strand Mismatch: Ang SHS strand mong '{user_strand}' ay iba sa karaniwang strand ({', '.join(rec_strands)})."
                    )
                    fired_rules.append({
                        "rule_id": "R-STRAND-PENALTY",
                        "condition": f"IF shs_strand ('{user_strand}') NOT IN {rec_strands}",
                        "action": f"Apply prerequisite bridging penalty to {frame.name}",
                        "cf_delta": -0.45,
                        "score_delta": -12.0,
                    })

            for rule_id, slot_key, slot_val, mapping, bonus_pts, cf_step, label_prefix in domain_rules:
                if slot_val and slot_val in mapping:
                    if frame.frame_id in mapping[slot_val]:
                        rule_bonus += bonus_pts
                        cf = mycin_combine_cf(cf, cf_step)
                        reasoning_trace.append(
                            f"[PASS +{bonus_pts:.1f}% | CF +{cf_step:.2f}] {label_prefix}: Tugma ang pinili mong '{slot_val}' sa {frame.name}."
                        )
                        fired_rules.append({
                            "rule_id": rule_id,
                            "condition": f"IF {slot_key} == '{slot_val}'",
                            "action": f"Confirm domain fit for {frame.name}",
                            "cf_delta": cf_step,
                            "score_delta": bonus_pts,
                        })

            # Dedicated High-Precision Rule for Explicit Hospitality & Tourism Career Choice
            if user_setting == "Hospitality & Tourism" and frame.frame_id in ("bshm", "bstm"):
                rule_bonus += 10.5
                cf = mycin_combine_cf(cf, 0.48)
                reasoning_trace.append(
                    f"[PASS +10.5% | CF +0.48] Direct Hospitality & Tourism Match: Eksakto ang {frame.name} sa pinili mong Hotels, Resorts, Airlines & Tourism career path."
                )
                fired_rules.append({
                    "rule_id": "R-HOSP-DIRECT",
                    "condition": "IF work_setting == 'Hospitality & Tourism' AND course IN {BSHM, BSTM}",
                    "action": f"Prioritize {frame.name} as primary Hospitality/Tourism degree",
                    "cf_delta": 0.48,
                    "score_delta": 10.5,
                })

            lic_val, lic_src = frame.get_slot("licensure_board")
            is_non_board = "Non-Board" in str(lic_val)
            if user_lic_pref == "PRC Board Preferred":
                if not is_non_board:
                    rule_bonus += 5.0
                    cf = mycin_combine_cf(cf, 0.32)
                    reasoning_trace.append(
                        f"[PASS +5.0% | CF +0.32] PRC Board Exam Match: May PRC Board Exam ito ({lic_val}), tugma sa gusto mo."
                    )
                    fired_rules.append({
                        "rule_id": "R-LIC-BOARD",
                        "condition": "IF licensure_pref == 'PRC Board Preferred' AND board_required == True",
                        "action": f"Boost {frame.name} ({lic_val})",
                        "cf_delta": 0.32,
                        "score_delta": 5.0,
                    })
                else:
                    rule_bonus -= 5.0
                    cf = mycin_combine_cf(cf, -0.25)
                    reasoning_trace.append(
                        f"[PENALTY -5.0% | CF -0.25] Non-Board Track: Walang PRC Board Exam ang course na ito ({lic_val})."
                    )
                    fired_rules.append({
                        "rule_id": "R-LIC-MISMATCH",
                        "condition": "IF licensure_pref == 'PRC Board Preferred' AND board_required == False",
                        "action": f"Penalize non-board track {frame.name}",
                        "cf_delta": -0.25,
                        "score_delta": -5.0,
                    })
            elif user_lic_pref == "Non-Board Preferred":
                if is_non_board:
                    rule_bonus += 5.0
                    cf = mycin_combine_cf(cf, 0.32)
                    reasoning_trace.append(
                        f"[PASS +5.0% | CF +0.32] Non-Board Match: Skills-based / portfolio track ito, tugma sa preference mo."
                    )
                    fired_rules.append({
                        "rule_id": "R-LIC-NONBOARD",
                        "condition": "IF licensure_pref == 'Non-Board Preferred' AND board_required == False",
                        "action": f"Boost skills-based track {frame.name}",
                        "cf_delta": 0.32,
                        "score_delta": 5.0,
                    })
                else:
                    rule_bonus -= 5.0
                    cf = mycin_combine_cf(cf, -0.25)
                    reasoning_trace.append(
                        f"[PENALTY -5.0% | CF -0.25] Board Track: Kailangan ng '{lic_val}' dito, pero Non-Board ang mas gusto mo."
                    )
                    fired_rules.append({
                        "rule_id": "R-LIC-PENALTY",
                        "condition": "IF licensure_pref == 'Non-Board Preferred' AND board_required == True",
                        "action": f"Penalize board-required track {frame.name}",
                        "cf_delta": -0.25,
                        "score_delta": -5.0,
                    })

            dur_val, dur_src = frame.get_slot("degree_duration")
            if user_dur_pref == "5+ Years Extended" and "5 Years" in str(dur_val):
                rule_bonus += 5.0
                cf = mycin_combine_cf(cf, 0.30)
                reasoning_trace.append(
                    f"[PASS +5.0% | CF +0.30] 5-Year Track Match: Handa ka sa {dur_val} na kailangan ng course na ito."
                )
                fired_rules.append({
                    "rule_id": "R-DUR-5YR",
                    "condition": "IF duration_pref == '5+ Years Extended' AND degree_duration >= 5",
                    "action": f"Confirm extended duration commitment for {frame.name}",
                    "cf_delta": 0.30,
                    "score_delta": 5.0,
                })
            elif user_dur_pref == "4 Years Standard" and "5 Years" in str(dur_val):
                rule_bonus -= 4.5
                cf = mycin_combine_cf(cf, -0.22)
                reasoning_trace.append(
                    f"[NOTE -4.5% | CF -0.22] Extended Study Duration: {dur_val} ang course na ito (mas mahaba sa 4-year standard)."
                )
                fired_rules.append({
                    "rule_id": "R-DUR-PENALTY",
                    "condition": "IF duration_pref == '4 Years Standard' AND degree_duration >= 5",
                    "action": f"Apply duration mismatch adjustment for {frame.name}",
                    "cf_delta": -0.22,
                    "score_delta": -4.5,
                })

            final_match = max(5.0, min(99.5, base_match + rule_bonus))

            resolved_slots = frame.resolve_all_slots()
            inherited_count = sum(1 for s in resolved_slots.values() if s["is_inherited"])
            own_count = len(resolved_slots) - inherited_count

            results.append({
                "frame": frame,
                "tvec": tv,
                "base_match": base_match,
                "rule_bonus": rule_bonus,
                "match": final_match,
                "certainty_factor": round(cf, 3),
                "dist": dist,
                "inheritance_chain": frame.get_inheritance_chain(),
                "resolved_slots": resolved_slots,
                "inherited_count": inherited_count,
                "own_count": own_count,
                "reasoning_trace": reasoning_trace,
                "fired_rules": fired_rules,
            })

        results.sort(key=lambda x: x["match"], reverse=True)
        return results

    def explain_contrast(self, res_a: Dict[str, Any], res_b: Dict[str, Any], profile: dict) -> Dict[str, Any]:
        """Counterfactual Contrastive Explanation: Why Course A ranks differently from Course B."""
        fa, fb = res_a["frame"], res_b["frame"]
        score_diff = res_a["match"] - res_b["match"]
        cf_diff = res_a["certainty_factor"] - res_b["certainty_factor"]

        dim_advantages = []
        for k in DIM_KEYS:
            u_val = profile[k]
            diff_a = abs(u_val - res_a["tvec"][k])
            diff_b = abs(u_val - res_b["tvec"][k])
            adv = diff_b - diff_a
            dim_advantages.append((adv, k, u_val, res_a["tvec"][k], res_b["tvec"][k]))
        dim_advantages.sort(reverse=True)

        rules_a = {r["rule_id"]: r for r in res_a["fired_rules"] if r["rule_id"] != "R-VEC-8D"}
        rules_b = {r["rule_id"]: r for r in res_b["fired_rules"] if r["rule_id"] != "R-VEC-8D"}
        unique_to_a = [rules_a[rid] for rid in rules_a if rid not in rules_b]
        unique_to_b = [rules_b[rid] for rid in rules_b if rid not in rules_a]

        return {
            "course_a": fa.name,
            "course_b": fb.name,
            "score_diff": round(score_diff, 1),
            "cf_diff": round(cf_diff, 3),
            "top_dim_advantages": dim_advantages[:3],
            "unique_rules_a": unique_to_a,
            "unique_rules_b": unique_to_b,
        }
