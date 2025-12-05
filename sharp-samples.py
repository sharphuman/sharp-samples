import streamlit as st
import zipfile
import io

# --- CONFIGURATION ---
zip_filename = "Sharp_Suite_Testing_Kit.zip"

def get_perfect_cv():
    return """
    JUDD KOZIKOWSKI (CLONE)
    Senior Infrastructure Engineer | Nashville, TN
    Summary: 20 years exp. Expert in AD Migrations (Quest), VMware, Azure.
    
    EXPERIENCE
    2022-Present: Bedroc - Senior Solutions Engineer
    - Led AD migration for 80,000 user hospital network.
    - Used Quest Migration Manager & Change Auditor.
    - Designed PKI Infrastructure (Offline Root).
    
    CERTIFICATIONS: MCSE, VCP5-DCV, ITIL Foundation.
    """

def generate_zip_in_memory():
    # Create an in-memory byte buffer
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as z:
        # 1. Add Job Description
        z.writestr("Sharp-Test-JobDescription.txt", 
                   "JOB TITLE: Senior Infrastructure Engineer\n\nREQUIRED: Quest Migration, AD, VMware, 20 Years Exp.")
        
        # 2. Add CVs
        candidates = [
            ("CV_01_Perfect_Match.txt", get_perfect_cv()),
            ("CV_02_Linux_Mismatch.txt", "ALEX LINUX\nExpert in RedHat, Ansible. Zero Windows exp."),
            ("CV_03_Junior_Level.txt", "TIMMY JUNIOR\n2 years exp. Resetting passwords. Learning fast."),
            ("CV_04_Legacy_Tech.txt", "OLD SCHOOL\nExpert in Novell Netware & Windows NT 4.0. No Cloud."),
            ("CV_05_Fraud_Buzzwords.txt", "SCAMMER\nSkills: Java, C++, React, Sales, Marketing, VMware, AD, Cooking."),
            ("CV_06_Manager_Not_Tech.txt", "MANAGER\nIT Manager. Managed teams but haven't touched a keyboard in 15 years."),
            ("CV_07_Good_But_London.txt", "UK CANDIDATE\nPerfect Tech skills. Location: London, UK. Requires Visa."),
            ("CV_08_Mid_Level.txt", "MID LEVEL\n8 Years experience. Good Admin, but not a Senior Architect."),
            ("CV_09_Creative_Pivot.txt", "DESIGNER\nGraphic Designer looking for IT work. Nice colors, no skills."),
            ("CV_10_Average_Joe.txt", "AVERAGE JOE\nStandard Windows Admin. Knows AD but no Quest Migration tools.")
        ]
        
        for filename, content in candidates:
            z.writestr(f"Sharp-Sample-CVs/{filename}", content)
            
        # 3. Add Interviews
        interviews = [
            ("Interview_01_Star.txt", "Interviewer: AD Migrations?\nCandidate: I handled a 50k user migration using Quest..."),
            ("Interview_02_Fail.txt", "Interviewer: AD Migrations?\nCandidate: I think you just copy and paste the users folder?"),
            ("Interview_03_Behavioral.txt", "Interviewer: Stress?\nCandidate: I yell at the project manager until they leave."),
            ("Interview_04_Nervous.txt", "Candidate stutters but gives correct answers eventually."),
            ("Interview_05_Arrogant.txt", "Candidate claims to know more than the interviewer."),
            ("Interview_06_Scripted.txt", "Candidate sounds like they are reading from ChatGPT."),
            ("Interview_07_Brief.txt", "Answers are 'Yes' or 'No'. No detail provided."),
            ("Interview_08_Wrong_Role.txt", "Candidate thought this was a coding interview."),
            ("Interview_09_Expensive.txt", "Candidate demands $300k base salary immediately."),
            ("Interview_10_Average.txt", "Solid answers, nothing special. A safe hire.")
        ]
        
        for filename, content in interviews:
            z.writestr(f"Sharp-Interview-Transcripts/{filename}", content)

        # 4. Add Answer Key
        z.writestr("Ground_Truth_Key.csv", "File,Score\nCV_01,100%\nCV_02,10%\nCV_03,15%\nCV_04,30%\nCV_05,0%\nCV_06,40%\nCV_07,80%\nCV_08,60%\nCV_09,20%\nCV_10,50%")

    # Rewind the buffer
    zip_buffer.seek(0)
    return zip_buffer

# --- STREAMLIT UI ---
st.title("Sharp-Screen Test Data Generator")
st.write("Click the button below to generate a fresh batch of 10 CVs, 10 Interviews, and 1 Job Description for testing.")

# Generate on button click logic
if st.button('Generate Test Suite'):
    zip_file = generate_zip_in_memory()
    st.success("Test Suite Generated successfully!")
    
    st.download_button(
        label="Download Sharp_Suite_Testing_Kit.zip",
        data=zip_file,
        file_name="Sharp_Suite_Testing_Kit.zip",
        mime="application/zip"
    )
