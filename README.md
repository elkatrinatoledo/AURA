# AURA — Frame-Based Expert System for College Course & Career Recommendation

## AI Concept Used
**Frame-Based Expert System** (3-level Frame Hierarchy with Slot Inheritance, IF-THEN Production Rules, and MYCIN Certainty Factors)

## Main Features
- **3-Level Frame Knowledge Base:** `Academic_Program_Root` -> `5 Field Cluster Frames` -> `30 Course Frames` with upward slot inheritance and slot overriding.
- **10-Question Student Assessment:** Captures SHS strand, 8 skill scores, and career preferences into `Student_Profile_Frame` (Working Memory) with live Top-4 updates.
- **Clear Explanation Tools:** Shows all fired IF-THEN rules, Certainty Factors (-1.0 to +1.0), inherited vs. course-specific slots, a What-If score adjuster, and a Course A vs. Course B comparison tool.

## How to Run
1. Extract this ZIP folder.
2. **Windows:** Double-click `run_aura_frame.bat` (or run `pip install -r requirements.txt` and then `streamlit run app.py`).
3. **Mac / Linux:** Run `bash run_aura_frame.sh`.

## v25 Polish
- Persistent tab bar (hindi na bumabalik sa unang tab kapag may ginalaw na filter/slider).
- Equal-spacing, mas readable na tabs; walang "tumatalon" na buttons kapag hinover.
- Bawat course (30) ay may sariling illustration (`course_art.py`), hindi na random photo.
- Redesigned "Bakit #1 mo" story card at 8 skill cards (kanya-kanyang icon at kulay).
- Mas malinis na Frame Hierarchy Map (grouped by field, no overlapping labels, click-to-focus).
- Visible na animated logo sa AURA AI Assistant.

## v26 Polish
- Tabs ay totoong buttons (isang malaking pindutan, hindi na bilog na radio); naaalala pa rin ang tab.
- Bagong "Head-to-Head Compare" (VS cards, skill bars, marker ng score mo, verdict).
- Panel View ay may malalaking CAPS headings, rule cards, inheritance flow, KPI tiles, at working-memory cards.
- Hero stats cards, shine/glow buttons na may icons.
- Chatbot: bagong welcome screen, starter questions, styled bubbles, at typing indicator.
