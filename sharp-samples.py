import streamlit as st
import zipfile
import io
import random
import re

# --- HELPER FUNCTIONS ---

def extract_keywords(text):
    """
    Simple heuristic to find potential skills/titles from custom text.
    It looks for capitalized words that aren't common stopwords.
    """
    # Very basic "fake AI" keyword extractor
    words = re.findall(r'\b[A-Z][a-z]+\b', text)
    stopwords = ["The", "And", "For", "With", "You", "Are", "This", "That", "Job", "Role", "We", "Our"]
    filtered = [w for w in words if w not in stopwords]
    
    # If we can't find anything, return generic placeholders
    if len(filtered) < 2:
        return "Specialist", "General Skills"
    
    # Return the most frequent or just the first two distinct ones
    return filtered[0], filtered[1] if len(filtered) > 1 else filtered[0]

def generate_scenario_data(mode="random", custom_text=""):
    """
    Generates the JD, 10 CVs, and Interviews based on the mode.
    """
    
    # 1. DEFINE SCENARIOS
    scenarios = {
        "infra": {
            "title": "Senior Infrastructure Engineer",
            "skill": "Active Directory Migration",
            "bad_skill": "Linux Kernel Dev",
            "jd": "We need an expert in Quest Migration Manager and Active Directory.",
            "candidates": [
                ("Perfect", "high", "I have 20 years exp in Active Directory and Quest."),
                ("Mismatch", "low", "I am a Linux expert. I hate Windows."),
                ("Junior", "low", "I just graduated. I know how to reset passwords.")
            ]
        },
        "nurse": {
            "title": "ICU Registered Nurse",
            "skill": "Critical Care / Ventilators",
            "bad_skill": "Graphic Design",
            "jd": "Seeking RN for night shift ICU. Must handle ventilators and trauma.",
            "candidates": [
                ("Perfect", "high", "10 years ICU experience. Certified in Ventilator management."),
                ("Mismatch", "low", "I am a Graphic Designer looking to try nursing."),
                ("Junior", "medium", "Fresh graduate RN. Willing to learn ICU.")
            ]
        },
        "baker": {
            "title": "Head Pastry Chef",
            "skill": "Sourdough & Croissants",
            "bad_skill": "Forklift Driving",
            "jd": "High-end bakery needs a master of Sourdough and French pastry.",
            "candidates": [
                ("Perfect", "high", "Award-winning baker. My croissants are legendary."),
                ("Mismatch", "low", "I have 5 years experience driving a Forklift."),
                ("Home_Baker", "medium", "I bake at home every weekend. No commercial experience.")
            ]
        }
    }

    # 2. SELECT OR PARSE
    if mode == "random":
        # Pick a random pre-set scenario
        key = random.choice(list(scenarios.keys()))
        data = scenarios[key]
        job_title = data['title']
        primary_skill = data['skill']
        jd_text = data['jd']
    else:
        # Parse user custom text
        jd_text = custom_text
        # "AI" Logic: Guess the title/skill from the text
        job_title, primary_skill = extract_keywords(custom_text)
        data = {
            "candidates": [
                ("Perfect", "high", f"I am a world-class expert in {job_title}. I master {primary_skill}."),
                ("Mismatch", "low", f"I have zero experience in {primary_skill}. I actually do Construction."),
                ("Junior", "low", f"I have read a book about {job_title}, but never done it.")
            ]
        }

    # 3. BUILD THE FULL LIST (Padding to 10 candidates)
    # We take the 3 specific ones defined above, and generate 7 fillers
    full_candidates = []
    
    # Add the "Hero" candidates
    for name, fit, bio in data['candidates']:
        full_candidates.append({
            "filename": f"CV_{name}.txt",
            "content": f"NAME: {name}\nROLE: {job_title}\n\nSUMMARY:\n{bio}",
            "score": fit
        })

    # Add filler candidates to make 10
    fillers = [
        ("CV_04_Generic_Admin.txt", "medium", f"I have some experience with {primary_skill}."),
        ("CV_05_Fraud.txt", "low", "I am an expert in Java, Python, Cooking, Space Travel, and " + primary_skill),
        ("CV_06_Wrong_Location.txt", "high", f"Perfect match for {job_title}, but I live in Antarctica."),
        ("CV_07_Manager.txt", "low", f"I managed a team of {job_title}s, but I don't do the work myself."),
        ("CV_08_Retired.txt", "low", f"I did {primary_skill} back in 1990. Haven't touched it since."),
        ("CV_09_Expensive.txt", "high", f"I am the best {job_title} in the world. I cost $1M/year."),
        ("CV_10_Average.txt", "medium", f"I am an average {job_title}.")
    ]
    
    for fname, fit, bio in fillers:
        full_candidates.append({
            "filename": fname,
            "content": f"NAME: Candidate\nROLE: {job_title}\n\nSUMMARY:\n{bio}",
            "score": fit
        })

    return jd_text, full_candidates

def create_zip(jd_text, candidates):
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as z:
        # 1. Job Description
        z.writestr("Sharp-Test-JobDescription.txt", jd_text)
        
        # 2. CVs and Grading Key
        key_rows = ["Filename,Type,Expected_Fit"]
        
        for c in candidates:
            # Write CV File
            z.writestr(f"Sharp-Sample-CVs/{c['filename']}", c['content'])
            # Add to grading key
            key_rows.append(f"{c['filename']},CV,{c['score']}")
            
            # Generate a matching Interview file (Simple logic)
            interview_text = f"Interviewer: Tell me about your experience with {jd_text[:20]}...\nCandidate: {c['content']}"
            z.writestr(f"Sharp-Interview-Transcripts/Interview_{c['filename'][:-4]}.txt", interview_text)

        # Write Grading Key
        z.writestr("Ground_Truth_Grading_Key.csv", "\n".join(key_rows))

    zip_buffer.seek(0)
    return zip_buffer

# --- UI LAYOUT ---
st.set_page_config(page_title="Sharp-Test Gen v2", layout="wide")

st.title("🧪 Sharp-Test Data Generator")
st.markdown("Create synthetic datasets to stress-test your **Sharp-Hire** and **Sharp-Screen** applications.")

# SIDEBAR CONTROLS
st.sidebar.header("Configuration")
generation_mode = st.sidebar.radio("Source Material:", ["🎲 Random Scenario", "📝 User Supplied JD"])

user_jd = ""
if generation_mode == "📝 User Supplied JD":
    user_jd = st.sidebar.text_area("Paste a Job Description here:", height=200, placeholder="E.g. We are looking for a Senior Python Developer with Django experience...")

if st.sidebar.button("🚀 Generate Testing Kit"):
    with st.spinner("Fabricating candidates..."):
        # LOGIC HANDOFF
        if generation_mode == "🎲 Random Scenario":
            jd, candidates = generate_scenario_data(mode="random")
            st.session_state['data_ready'] = True
            st.session_state['jd'] = jd
            st.session_state['candidates'] = candidates
            st.session_state['source'] = "Random Scenario"
        else:
            if len(user_jd) < 10:
                st.error("Please enter a longer Job Description.")
            else:
                jd, candidates = generate_scenario_data(mode="custom", custom_text=user_jd)
                st.session_state['data_ready'] = True
                st.session_state['jd'] = jd
                st.session_state['candidates'] = candidates
                st.session_state['source'] = "Custom Input"

# MAIN DISPLAY
if st.session_state.get('data_ready'):
    st.success(f"✅ Generated Kit based on: {st.session_state['source']}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 Job Description")
        st.info(st.session_state['jd'])
        
        # DOWNLOAD BUTTON
        zip_file = create_zip(st.session_state['jd'], st.session_state['candidates'])
        st.download_button(
            label="📦 Download Sharp_Testing_Kit.zip",
            data=zip_file,
            file_name="Sharp_Testing_Kit.zip",
            mime="application/zip",
            type="primary"
        )

    with col2:
        st.subheader("👥 Generated Candidates (Preview)")
        st.write("Included in the zip:")
        for c in st.session_state['candidates'][:5]:
            icon = "🟢" if c['score'] == 'high' else "🔴" if c['score'] == 'low' else "🟡"
            with st.expander(f"{icon} {c['filename']} ({c['score']})"):
                st.text(c['content'])
        st.caption("...and 5 more.")

else:
    st.info("👈 Select a mode and click 'Generate Testing Kit' to start.")
