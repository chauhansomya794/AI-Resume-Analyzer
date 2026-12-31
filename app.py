import os, json
import io
import smtplib
from email.message import EmailMessage

import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from database import (
    create_database,
    signup_user,
    login_user,
    get_username_by_email,
    save_analysis,
    get_history,
    delete_history,
    change_password,
    generate_otp,
    save_reset_otp,
    verify_reset_otp,
    reset_user_password
)
from analyzer import (
    extract_resume_text,
    calculate_ats_score,
    analyze_with_ai,
    improve_resume_with_ai
)
from report import (
    create_pdf_report,
    create_improved_resume_pdf
)
from resume_templates import create_template_resume
load_dotenv()
def send_reset_otp_email(receiver_email, otp):

    sender_email = os.getenv("EMAIL_ADDRESS")
    app_password = os.getenv("EMAIL_APP_PASSWORD")

    if not sender_email or not app_password:
        raise ValueError("Email settings are missing in .env file.")

    message = EmailMessage()

    message["Subject"] = "AI Resume Analyzer - Password Reset OTP"
    message["From"] = sender_email
    message["To"] = receiver_email

    message.set_content(f"""
Hello,

Your password reset OTP is: {otp}

This OTP is valid for 5 minutes.

If you did not request a password reset, ignore this email.

Regards,
AI Resume Analyzer Team
""")

    with smtplib.SMTP("smtp.gmail.com", 587) as server:

        server.starttls()

        server.login(sender_email, app_password)

        server.send_message(message)
create_database()

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)
# ==============================
# PROFESSIONAL UI DESIGN
# ==============================

st.markdown("""
<style>

.stApp {
    background-color: #f5f7fb;
}

[data-testid="stSidebar"] {
    background-color: #172554;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

h1 {
    color: #172554;
    font-weight: 800;
}

h2, h3 {
    color: #1e3a8a;
}

.stButton > button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 20px;
    font-weight: bold;
}

.stButton > button:hover {
    background-color: #1d4ed8;
    color: white;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.stProgress > div > div > div {
    background-color: #2563eb;
}

</style>
""", unsafe_allow_html=True)


# Professional Header

st.markdown("""
<div style="
    background: linear-gradient(90deg,#172554,#2563eb);
    padding: 25px;
    border-radius: 15px;
    margin-bottom: 20px;
">

<h1 style="color:white; text-align:center;">
📄 AI Resume Analyzer
</h1>

<p style="color:white; text-align:center; font-size:18px;">
Smart AI Powered Resume Analysis & ATS Checker
</p>

</div>
""", unsafe_allow_html=True)

# Login session
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""


# ==============================
# LOGIN AND SIGNUP PAGE
# ==============================

if not st.session_state.logged_in:

    st.title("🔐 Welcome to AI Resume Analyzer")

    tab1, tab2, tab3 = st.tabs([
    "Login",
    "Signup",
    "Forgot Password"
])
    # ==============================
    # LOGIN SECTION
    # ==============================

    with tab1:

        st.subheader("Login to Your Account")

        with st.form("login_form"):

            username = st.text_input("Username")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_submit = st.form_submit_button("Login")

            if login_submit:

                if not username.strip() or not password:

                    st.error("Please enter username and password.")

                else:

                    success, message = login_user(
                        username,
                        password
                    )

                    if success:

                        st.session_state.logged_in = True
                        st.session_state.username = username.strip()

                        st.success(message)

                        st.rerun()

                    else:

                        st.error(message)

    # ==============================
    # SIGNUP SECTION
    # ==============================

    with tab2:

        st.subheader("Create New Account")

        with st.form("signup_form"):

            new_username = st.text_input("Create Username")

            new_email = st.text_input(
                "Enter Email Address",
                placeholder="example@gmail.com"
            )

            new_password = st.text_input(
                "Create Password",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            signup_submit = st.form_submit_button("Signup")

            if signup_submit:

                if not new_username.strip():

                    st.error("Please enter username.")

                elif len(new_username.strip()) < 3:

                    st.error("Username must contain at least 3 characters.")

                elif not new_email.strip():

                    st.error("Please enter your email address.")

                elif "@" not in new_email or "." not in new_email:

                    st.error("Please enter a valid email address.")

                elif not new_password:

                    st.error("Please enter password.")

                elif len(new_password) < 8:

                    st.error("Password must contain at least 8 characters.")

                elif not any(c.isupper() for c in new_password):

                    st.error("Password must contain an uppercase letter.")

                elif not any(c.islower() for c in new_password):

                    st.error("Password must contain a lowercase letter.")

                elif not any(c.isdigit() for c in new_password):

                    st.error("Password must contain a number.")

                elif new_password != confirm_password:

                    st.error("Passwords do not match!")

                else:

                    success, message = signup_user(
                        new_username.strip(),
                        new_password,
                        new_email.strip()
                    )

                    if success:

                        st.success(
                            "Account created successfully! Now login."
                        )

                    else:

                        st.error(message)
                            # ==============================
    # FORGOT PASSWORD SECTION
    # ==============================

    with tab3:

        st.subheader("🔐 Reset Your Password")

        st.write("Enter your registered email to receive OTP.")

        with st.form("send_otp_form"):

            reset_email = st.text_input(
                "Registered Email Address"
            )

            send_otp_button = st.form_submit_button(
                "Send OTP"
            )

            if send_otp_button:

                if not reset_email.strip():

                    st.error("Please enter your email.")

                else:

                    username = get_username_by_email(
                        reset_email.strip()
                    )

                    if not username:

                        st.error("Email address not found.")

                    else:

                        try:

                            otp = generate_otp()

                            save_reset_otp(username, otp)

                            send_reset_otp_email(
                                reset_email.strip(),
                                otp
                            )

                            st.session_state["reset_username"] = username

                            st.success(
                                "OTP sent successfully! Check your email."
                            )

                        except Exception as e:

                            st.error(f"Email error: {e}")

        # OTP VERIFICATION

        if "reset_username" in st.session_state:

            st.divider()

            st.subheader("Verify OTP")

            with st.form("verify_otp_form"):

                entered_otp = st.text_input(
                    "Enter 6-digit OTP",
                    max_chars=6
                )

                verify_button = st.form_submit_button(
                    "Verify OTP"
                )

                if verify_button:

                    if verify_reset_otp(
                        st.session_state["reset_username"],
                        entered_otp
                    ):

                        st.session_state["otp_verified"] = True

                        st.success("OTP verified successfully!")

                    else:

                        st.error("Invalid or expired OTP.")

        # NEW PASSWORD SECTION

        if st.session_state.get("otp_verified", False):

            st.divider()

            st.subheader("Create New Password")

            with st.form("reset_password_form"):

                new_password = st.text_input(
                    "New Password",
                    type="password"
                )

                confirm_password = st.text_input(
                    "Confirm New Password",
                    type="password"
                )

                reset_button = st.form_submit_button(
                    "Reset Password"
                )

                if reset_button:

                    if not new_password or not confirm_password:

                        st.error("Please fill all fields.")

                    elif len(new_password) < 8:

                        st.error("Password must contain at least 8 characters.")

                    elif not any(c.isupper() for c in new_password):

                        st.error("Password must contain an uppercase letter.")

                    elif not any(c.islower() for c in new_password):

                        st.error("Password must contain a lowercase letter.")

                    elif not any(c.isdigit() for c in new_password):

                        st.error("Password must contain a number.")

                    elif new_password != confirm_password:

                        st.error("Passwords do not match.")

                    else:

                        success, message = reset_user_password(
                            st.session_state["reset_username"],
                            new_password
                        )

                        if success:

                            st.success(
                                "Password reset successfully! Please login."
                            )

                            del st.session_state["reset_username"]
                            del st.session_state["otp_verified"]

                        else:

                            st.error(message)

    # IMPORTANT: Stop application here until login
    st.stop()


# ==============================
# SIDEBAR SETTINGS
# ==============================

with st.sidebar:

    st.header("⚙️ Settings")

    st.success(
        f"Welcome, {st.session_state.username}"
    )

    if st.button("Logout", key="logout_button"):

        st.session_state.logged_in = False
        st.session_state.username = ""

        keys_to_delete = [
            "latest_result",
            "resume_text",
            "improved_resume",
            "template_pdf",
            "template_name"
        ]

        for key in keys_to_delete:

            if key in st.session_state:
                del st.session_state[key]

        st.rerun()

    st.divider()

    st.write(
        "Add your Groq API key to the `.env` file "
        "to enable AI analysis."
    )

    st.info(
        "Your resume text is processed for analysis "
        "and saved locally only as a summary/history record."
    )



    

tab1, tab2, tab3 = st.tabs([
    "🔍 Analyze Resume",
    "📊 Dashboard / History",
    "👤 My Profile"
])  

with tab1:
    left, right = st.columns(2)
    with left:
        name = st.text_input("Your name")
        role = st.text_input("Job role you are applying for", placeholder="e.g. Python Developer")
    with right:
        job_description = st.text_area("Paste job description (recommended)", height=150)
        uploaded_file = st.file_uploader("Upload resume (PDF)", type=["pdf"])

    if st.button("Analyze Resume", type="primary", use_container_width=True):

        if not name.strip():
            st.error("Please enter your name.")

        elif not uploaded_file:
            st.error("Please upload your resume PDF first.")

        elif not role.strip():
            st.error("Please enter the job role.")

        else:

            with st.spinner("Analyzing your resume using AI..."):

                try:

                    resume_text = extract_resume_text(uploaded_file)

                    if not resume_text or len(resume_text.strip()) < 50:

                        st.error(
                            "Unable to read resume. Please upload a valid text-based PDF."
                        )

                    else:

                        ats_score, matched, missing = calculate_ats_score(
                            resume_text,
                            job_description,
                            role
                        )

                        ai_result = analyze_with_ai(
                            resume_text,
                            role,
                            job_description
                        )

                        result = {

                            "name": name.strip(),

                            "job_role": role.strip(),

                            "resume_score": int(
                                ai_result.get("resume_score", ats_score)
                            ),

                            "ats_score": int(ats_score),

                            "summary": ai_result.get(
                                "summary",
                                "Analysis completed."
                            ),

                            "strengths": ai_result.get(
                                "strengths", []
                            ),

                            "weaknesses": ai_result.get(
                                "weaknesses", []
                            ),

                            "suggestions": ai_result.get(
                                "suggestions", []
                            ),

                            "matched_keywords": matched,

                            "missing_keywords": missing

                        }

                        st.session_state["resume_text"] = resume_text

                        st.session_state["latest_result"] = result

                        # Clear previous improvements

                        for key in [
                            "improved_resume",
                            "template_pdf",
                            "template_name"
                        ]:

                            st.session_state.pop(key, None)

                        save_analysis(
                            result,
                            username=st.session_state.username
                        )

                        st.success(
                            "Resume analyzed successfully!"
                        )

                        st.rerun()

                except Exception as e:

                    st.error(
                        f"Resume analysis failed: {str(e)}"
                    )
# CLEAR ANALYSIS BUTTON
# ==============================

if "latest_result" in st.session_state:

    if st.button("🗑️ Clear Current Analysis"):

        keys_to_clear = [
            "latest_result",
            "resume_text",
            "improved_resume",
            "template_pdf",
            "template_name"
        ]

        for key in keys_to_clear:

            if key in st.session_state:
                del st.session_state[key]

        st.success("Analysis cleared successfully!")

        st.rerun()

    if "latest_result" in st.session_state:
        r = st.session_state["latest_result"]
        st.divider()
        st.subheader("Your Analysis Result")
        c1, c2 = st.columns(2)
        c1.metric("Resume Score", f'{r["resume_score"]}/100')
        c2.metric("ATS Keyword Score", f'{r["ats_score"]}/100')
        st.divider()

        st.subheader("🎯 ATS Score Feedback")

        ats = r["ats_score"]

        st.progress(ats / 100)

        if ats >= 80:
            st.success("Excellent! Your resume has a strong ATS score.")

        elif ats >= 60:
            st.info("Good! Your resume needs a few improvements.")

        elif ats >= 40:
            st.warning("Average! You should improve your resume keywords.")

        else:
            st.error("Low ATS Score! Your resume needs major improvements.")

        st.write(f"Your ATS Score is {ats}/100")
        st.markdown("### Summary")
        st.write(r["summary"])
        for heading, key in [
            ("Strengths", "strengths"),
            ("Areas to improve", "weaknesses"),
            ("Suggestions", "suggestions")
        ]:
            st.markdown(f"### {heading}")

            values = r.get(key, [])

            if values:
                for item in values:
                    st.write("✅ " + str(item))
            else:
                st.write("Not available.")

        st.divider()

        st.subheader("🚀 AI Resume Rewriter")

        st.write(
            "Generate an improved version of your resume using Groq AI."
        )

        if st.button("✨ Improve My Resume"):

            with st.spinner("AI is improving your resume..."):

                try:
                    improved_resume = improve_resume_with_ai(
                        st.session_state["resume_text"],
                        r["job_role"]
                    )

                    st.session_state["improved_resume"] = improved_resume

                except Exception as e:
                    st.error(f"Error: {e}")

        if "improved_resume" in st.session_state:

            st.markdown("### Your Improved Resume")

            st.text_area(
                "Improved Content",
                value=st.session_state["improved_resume"],
                height=400
            )

            st.download_button(
                "📥 Download Improved Resume",
                data=st.session_state["improved_resume"],
                file_name="improved_resume.txt",
                mime="text/plain"
            )

            # ==============================
            # EXCEL DOWNLOAD FEATURE
            # ==============================

            history_df = pd.DataFrame(
                get_history(st.session_state.username)
            )

            if not history_df.empty:

                st.subheader("📊 Download History as Excel")

                excel_buffer = io.BytesIO()

                with pd.ExcelWriter(
                    excel_buffer,
                    engine="openpyxl"
                ) as writer:

                    history_df.to_excel(
                        writer,
                        index=False,
                        sheet_name="Resume History"
                    )

                st.download_button(
                    label="📥 Download History as Excel",
                    data=excel_buffer.getvalue(),
                    file_name="Resume_Analysis_History.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            improved_pdf = create_improved_resume_pdf(
                st.session_state["improved_resume"]
            )

            st.download_button(
                label="📄 Download Improved Resume as PDF",
                data=improved_pdf,
                file_name="Improved_Resume.pdf",
                mime="application/pdf",
                use_container_width=True
            )

            st.divider()

            st.subheader("🎨 Professional Resume Templates")

            st.write(
                "Choose your favourite design "
                "and download your professional resume."
            )

            template_choice = st.selectbox(
                "Select Resume Template",
                [
                    "Professional",
                    "Modern",
                    "ATS-Friendly"
                ]
            )

            if st.button("Generate Professional Resume"):

                try:

                    template_pdf = create_template_resume(
                        st.session_state["improved_resume"],
                        template_choice
                    )

                    st.session_state["template_pdf"] = template_pdf

                    st.session_state["template_name"] = template_choice

                    st.success("Resume generated successfully!")

                except Exception as e:

                    st.error(f"Resume generation error: {e}")

            if "template_pdf" in st.session_state:

                st.download_button(
                    label="📥 Download Professional Resume",
                    data=st.session_state["template_pdf"],
                    file_name=f'{st.session_state["template_name"]}_Resume.pdf',
                    mime="application/pdf",
                    use_container_width=True
                )

        st.divider()
        st.subheader("📊 Skills Analysis")

        matched_count = len(r["matched_keywords"])
        missing_count = len(r["missing_keywords"])
        total_skills = matched_count + missing_count

        if total_skills > 0:
            match_percentage = (matched_count / total_skills) * 100
            st.progress(match_percentage / 100)
            st.metric(
                "Skills Match Percentage",
                f"{match_percentage:.1f}%"
            )
        else:
            st.info("No skills available for comparison.")

        st.markdown("### Keyword check")
        a, b = st.columns(2)
        a.write("**Matched keywords**")
        a.write(", ".join(r["matched_keywords"]) or "None")
        b.write("**Missing keywords**")
        b.write(", ".join(r["missing_keywords"]) or "None")
        # ==================================
# =====================================
# DETAILED JOB MATCH REPORT
# =====================================

    if "latest_result" in st.session_state:

        r = st.session_state["latest_result"]

        st.divider()

        st.subheader("🎯 Detailed Job Match Report")

        matched = r.get("matched_keywords", [])
        missing = r.get("missing_keywords", [])

        total = len(matched) + len(missing)

        if total > 0:

            percentage = len(matched) / total * 100

            st.metric(
                "Job Match Percentage",
                f"{percentage:.1f}%"
            )

            st.progress(percentage / 100)

            col1, col2 = st.columns(2)

            with col1:

                st.markdown("### ✅ Matched Skills")

                for skill in matched:
                    st.success(skill)

            with col2:

                st.markdown("### ❌ Missing Skills")

                for skill in missing:
                    st.warning(skill)

        else:

            st.info("No keywords available.")

        st.divider()

        st.subheader("📄 Download Analysis Report")

        try:

            pdf = create_pdf_report(r)

            st.download_button(
                "Download PDF Report",
                data=pdf,
                file_name="AI_Resume_Analysis.pdf",
                mime="application/pdf"
            )

        except Exception as e:

            st.error(f"PDF Error: {e}")

with tab2:
    st.subheader("Analysis History")
    history = get_history(st.session_state.username)

    if history:
        df = pd.DataFrame(history)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.divider()

        st.subheader("📥 Download Analysis History")

        csv_data = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            label="Download History as CSV",
            data=csv_data,
            file_name="resume_analysis_history.csv",
            mime="text/csv"
        )

        st.markdown("### Score overview")
        st.bar_chart(df.set_index("created_at")[["resume_score", "ats_score"]])

        selected = st.number_input("Enter history ID to delete", min_value=1, step=1)

        if st.button("Delete selected history"):
            deleted = delete_history(
                int(selected),
                st.session_state.username
            )

            if deleted:
                st.success("History deleted successfully!")
            else:
                st.error("History ID not found in your account.")

            st.rerun()

        # ==============================
        # RESUME COMPARISON SYSTEM
        # ==============================

        st.divider()

        st.subheader("📊 Resume Comparison")

        st.write(
            "Compare your previous resume analyses "
            "and check your improvement."
        )

        if len(history) >= 2:

            resume_options = {
                f"ID {item['id']} - {item['job_role']} - ATS {item['ats_score']}": item
                for item in history
            }

            col1, col2 = st.columns(2)

            with col1:

                first_resume = st.selectbox(
                    "Select First Resume",
                    list(resume_options.keys()),
                    index=0
                )

            with col2:

                second_resume = st.selectbox(
                    "Select Second Resume",
                    list(resume_options.keys()),
                    index=1
                )

            if st.button("Compare Resumes"):

                resume1 = resume_options[first_resume]
                resume2 = resume_options[second_resume]

                if resume1["id"] == resume2["id"]:

                    st.warning("Please select two different resumes.")

                else:

                    score1 = resume1["ats_score"]
                    score2 = resume2["ats_score"]

                    st.markdown("### Comparison Results")

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "First Resume ATS",
                        f"{score1}/100"
                    )

                    c2.metric(
                        "Second Resume ATS",
                        f"{score2}/100"
                    )

                    difference = score2 - score1

                    c3.metric(
                        "Score Difference",
                        f"{difference:+d}",
                        delta=f"{difference:+d} points"
                    )

                    comparison_df = pd.DataFrame({
                        "Resume": ["First Resume", "Second Resume"],
                        "ATS Score": [score1, score2],
                        "Resume Score": [
                            resume1["resume_score"],
                            resume2["resume_score"]
                        ]
                    })

                    st.bar_chart(
                        comparison_df.set_index("Resume")
                    )

                    if difference > 0:

                        st.success(
                            f"Congratulations! Your ATS score improved by {difference} points."
                        )

                    elif difference < 0:

                        st.warning(
                            f"Your ATS score decreased by {abs(difference)} points. "
                            "Consider improving your resume."
                        )

                    else:

                        st.info(
                            "Both resumes have the same ATS score."
                        )

        else:

            st.info(
                "You need at least two resume analyses "
                "to use the comparison feature."
            )

    else:
        st.info("No analysis history yet. Analyze a resume to see it here.")

# ==============================
# USER PROFILE DASHBOARD
# ==============================

with tab3:

    st.title("👤 My Profile")

    st.write("Welcome to your personal dashboard!")

    st.divider()

    st.subheader("Account Information")

    col1, col2 = st.columns(2)

    with col1:
        st.info(f"Username: {st.session_state.username}")

    with col2:
        st.success("Account Status: Active")

    st.divider()

    st.subheader("📊 Your Resume Statistics")

    history = get_history(st.session_state.username)

    if history:

        df = pd.DataFrame(history)

        total_resumes = len(df)

        average_score = df["ats_score"].mean()

        best_score = df["ats_score"].max()

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Resumes Analyzed",
            total_resumes
        )

        col2.metric(
            "Average ATS Score",
            f"{average_score:.1f}/100"
        )

        col3.metric(
            "Best ATS Score",
            f"{best_score}/100"
        )

        st.divider()

        st.subheader("Your ATS Score History")

        st.line_chart(
            df["ats_score"]
        )

    else:

        st.info(
            "You have not analyzed any resume yet."
        )
        # ==============================
# ==============================
# CHANGE PASSWORD SECTION
# ==============================

with tab3:

    st.divider()

    st.subheader("🔐 Change Account Password")

    with st.form("change_password_form"):

        old_password = st.text_input(
            "Current Password",
            type="password"
        )

        new_password = st.text_input(
            "New Password",
            type="password"
        )

        confirm_new_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        change_submit = st.form_submit_button(
            "🔒 Change Password"
        )

        if change_submit:

            if not old_password or not new_password or not confirm_new_password:

                st.error("Please fill all password fields.")

            elif len(new_password) < 8:

                st.error("Password must contain at least 8 characters.")

            elif not any(c.isupper() for c in new_password):

                st.error("Password must contain one uppercase letter.")

            elif not any(c.islower() for c in new_password):

                st.error("Password must contain one lowercase letter.")

            elif not any(c.isdigit() for c in new_password):

                st.error("Password must contain at least one number.")

            elif new_password != confirm_new_password:

                st.error("New passwords do not match.")

            elif old_password == new_password:

                st.warning("New password must be different.")

            else:

                try:

                    success, message = change_password(
                        st.session_state.username,
                        old_password,
                        new_password
                    )

                    if success:

                        st.success("Password changed successfully!")

                    else:

                        st.error(message)

                except Exception as e:

                    st.error(f"Something went wrong: {e}")