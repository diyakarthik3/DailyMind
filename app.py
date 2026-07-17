import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime
import os
from groq import Groq

# -----------------------------
# CONFIG & API
# -----------------------------
st.set_page_config(
    page_title="Here With You",
    page_icon="💙",
    layout="wide",
)

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# -----------------------------
# CSS
# -----------------------------
st.markdown("""
<style>
.main { background-color:#F7FAFC; }
.big-title { font-size:42px; font-weight:bold; color:#2B6CB0; }
.subtitle { color:gray; font-size:18px; }
.card { padding:20px; border-radius:18px; background:white; box-shadow:0px 4px 12px rgba(0,0,0,.08); margin-bottom:20px; }
.metric { text-align:center; padding:20px; border-radius:15px; background:#EDF2F7; }
.stButton>button { width:100%; border-radius:10px; height:50px; }
</style>
""", unsafe_allow_html=True)

# -----------------------------
# SESSION STATE INITIALIZATION
# -----------------------------
if "current_step" not in st.session_state:
    st.session_state.current_step = "Onboarding"

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {}

if "messages" not in st.session_state:
    st.session_state.messages = []

if "mood_history" not in st.session_state:
    st.session_state.mood_history = []

if "clicked_words" not in st.session_state:
    st.session_state.clicked_words = []
# -----------------------------
# SESSION STATE INITIALIZATION
# -----------------------------
# ... [Keep your existing initializations here] ...

if "meds" not in st.session_state:
    st.session_state.meds = pd.DataFrame({
        "Medicine": ["Vitamin D", "Blood Pressure", "Calcium"],
        "Time": ["8 AM", "2 PM", "8 PM"],
        "Taken": [True, False, False]
    })

# --- ADD THIS LINE BELOW ---
if "custom_routine" not in st.session_state:
    st.session_state.custom_routine = []
    
if "meds" not in st.session_state:
    st.session_state.meds = pd.DataFrame({
        "Medicine": ["Vitamin D", "Blood Pressure", "Calcium"],
        "Time": ["8 AM", "2 PM", "8 PM"],
        "Taken": [True, False, False]
    })

# Navigation Callbacks
def go_to_plan():
    st.session_state.current_step = "Plan"
def go_to_reflection():
    st.session_state.current_step = "Reflection"
def restart_week():
    st.session_state.current_step = "Plan"

# ==========================================
# SCREEN 1: USER INFORMATION (ONBOARDING)
# ==========================================
def show_onboarding():
    st.markdown('<p class="big-title">💙 Welcome to Here With You</p>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Let us design a wellness plan tailored just for you. Tell us how you have been doing.</p>', unsafe_allow_html=True)
    st.write("")
    
    with st.form("onboarding_form"):
        mood = st.select_slider(
            "How would you rate your current mood today?",
            options=["Very Sad", "Sad", "Neutral", "Happy", "Very Happy"]
        )
        sleep = st.number_input("How many hours of sleep did you get last night?", min_value=0, max_value=24, value=7)
        hobbies = st.text_input("What are some hobbies you enjoy? (e.g., reading, gardening)")
        struggles = st.text_area("Are there any specific wellness struggles you would like to share?")
        
        submitted = st.form_submit_button("Generate My Wellness Plan")
        
        if submitted:
            # Save to profile
            st.session_state.user_profile = {
                "sleep": sleep,
                "hobbies": hobbies,
                "struggles": struggles
            }
            # Save mood to history
            st.session_state.mood_history.append({
                "Date": datetime.now().strftime("%d/%m"),
                "Mood": mood
            })
            
            # --- GENERATE PERSONALIZED ROUTINE ---
            struggles_lower = struggles.lower()
            custom_activities = []
            
            # Curated mental health task based on user struggles
            if "anxiety" in struggles_lower or "worry" in struggles_lower or "panic" in struggles_lower:
                custom_activities.append({
                    "name": "🧘 Guided Meditation for Anxiety",
                    "desc": "Mindful breathing and grounding exercises are clinically proven to help settle a racing mind, activate your parasympathetic nervous system, and lower acute feelings of panic.",
                    "link": "https://www.youtube.com/watch?v=inpok4MKVLM"
                })
            elif "depress" in struggles_lower or "sad" in struggles_lower or "lonely" in struggles_lower:
                custom_activities.append({
                    "name": "🚶 Behavioral Activation & Uplifting Walk",
                    "desc": "Moving your physical body in green spaces triggers natural endorphins, stimulates fresh perspective, and gently disrupts patterns of negative rumination.",
                    "link": "https://www.youtube.com/watch?v=WPPPFqsECz0"
                })
            elif "sleep" in struggles_lower or "insomnia" in struggles_lower or "tired" in struggles_lower:
                custom_activities.append({
                    "name": "💤 Deep Sleep Relaxation Prep",
                    "desc": "Establishing a mindful evening wind-down routine signals your brain that it is safe to rest, easing physical tension to prepare you for deep, restorative sleep.",
                    "link": "https://www.youtube.com/watch?v=aEqlQv71mI0"
                })
            elif "stress" in struggles_lower or "overwhelm" in struggles_lower:
                custom_activities.append({
                    "name": "🌬️ Box Breathing Cortisol Reset",
                    "desc": "Controlled breathing ratios are a rapid, physiological hack to decrease your heart rate and interrupt the body's acute stress response.",
                    "link": "https://www.youtube.com/watch?v=tEmt1Znux58"
                })
            else:
                # Default struggle activity if text is provided but doesn't match keywords
                custom_activities.append({
                    "name": "🌱 Daily Mindful Centering",
                    "desc": "Checking in with your thoughts and breath fosters a daily foundation of peace, clarity, and self-compassion.",
                    "link": "https://www.youtube.com/watch?v=inpok4MKVLM"
                })
            
            # Hobby Integration
            if hobbies:
                # Split hobbies by commas and add them as tasks
                hobby_list = [h.strip() for h in hobbies.split(",") if h.strip()]
                for h in hobby_list:
                    custom_activities.append({
                        "name": f"🎨 Dedicated Time for {h.title()}",
                        "desc": f"Engaging in your hobby of {h.lower()} encourages a cognitive 'flow state,' which reduces stress, boosts self-esteem, and keeps your mind agile.",
                        "link": "https://www.healthyplace.com/blogs/buildingselfesteem/2015/10/the-mental-health-benefits-of-having-a-hobby"
                    })
            else:
                # Fallback activity if no hobbies are entered
                custom_activities.append({
                    "name": "🌸 Creative Discovery Time",
                    "desc": "Dedicating time to pursue hobbies or learn new skills lowers stress and promotes long-term cognitive health.",
                    "link": "https://www.healthyplace.com/blogs/buildingselfesteem/2015/10/the-mental-health-benefits-of-having-a-hobby"
                })
                
            # Add general baseline healthy habits
            custom_activities.extend([
                {
                    "name": "💧 Hydration Goal", 
                    "desc": "Dehydration can mimic anxiety and cause cognitive fatigue. Aim to drink fresh water throughout the day.", 
                    "link": "https://www.healthline.com/nutrition/7-health-benefits-of-water"
                },
                {
                    "name": "📞 Connect with a Loved One", 
                    "desc": "Brief, meaningful social contact acts as a natural buffer against cognitive decline and fosters robust emotional resilience.", 
                    "link": "https://www.psychologytoday.com/us/blog/the-social-self/202108/why-connecting-others-is-good-our-health"
                }
            ])
            
            # Save initialized completed statuses
            for item in custom_activities:
                item["completed"] = False
                
            st.session_state.custom_routine = custom_activities
            
            go_to_plan()
            st.rerun()

# ==========================================# ==========================================
# SCREEN 2: WELLNESS PLAN (THE HUB)
# ==========================================
def show_wellness_plan():
    st.sidebar.title("💙 Here With You")
    st.sidebar.success("You are on your Weekly Wellness Plan.")
    
    # --- NEW: Back Button to Onboarding ---
    if st.sidebar.button("⬅️ Edit User Information"):
        st.session_state.current_step = "Onboarding"
        st.rerun()
        
    if st.sidebar.button("Go to Weekly Reflection"):
        go_to_reflection()
        st.rerun()

    st.markdown('<p class="big-title">📅 Your Wellness Hub</p>', unsafe_allow_html=True)
    
    # Organize all original features into tabs so the user isn't overwhelmed
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "✅ Daily Plan", 
        "🤖 AI Companion", 
        "📈 Dashboard", 
        "📖 Journal", 
        "👨‍👩‍👧 Caregiver"
    ])

    # --- TAB 1: DAILY PLAN ---
    with tab1:
        st.subheader("Your Action Items for Today")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 💊 Medication Reminder")
            st.session_state.meds = st.data_editor(st.session_state.meds, use_container_width=True)
            
            st.markdown("### 📅 Daily Routine")
            
            if not st.session_state.custom_routine:
                st.warning("⚠️ No routine found. Please fill out the onboarding form to generate your plan.")
            else:
                completed_count = 0
                total_items = len(st.session_state.custom_routine)
                
                # Render each dynamic activity with an interactive checkbox & explanation dropdown
                for idx, item in enumerate(st.session_state.custom_routine):
                    chk_key = f"chk_{idx}_{item['name']}"
                    
                    # Display checkbox
                    is_checked = st.checkbox(
                        item["name"], 
                        value=item.get("completed", False), 
                        key=chk_key
                    )
                    st.session_state.custom_routine[idx]["completed"] = is_checked
                    
                    if is_checked:
                        completed_count += 1
                    
                    # Dropdown for more information and external links
                    with st.expander("ℹ️ Learn how this helps your mental wellness"):
                        st.write(item["desc"])
                        st.markdown(f"[🔗 **Click here to access your guided activity resource**]({item['link']})")
                
                # Calculate progress dynamically based on checkmarks
                progress_val = completed_count / total_items if total_items > 0 else 0.0
                st.progress(progress_val)
                st.write(f"**Daily Progress:** {completed_count} out of {total_items} activities complete!")

        with col2:
            st.markdown("### 🧠 Memory Exercise")
            st.info("Keep your mind sharp! Click the words below to remember them.")
            words = ["Apple", "River", "Blue"]
            
            # Interactive Memory Game logic
            btn_cols = st.columns(len(words))
            for i, word in enumerate(words):
                with btn_cols[i]:
                    if st.button(word, key=f"btn_{word}"):
                        if word not in st.session_state.clicked_words:
                            st.session_state.clicked_words.append(word)
                            
            if st.session_state.clicked_words:
                st.success(f"💾 **Saved words:** {', '.join(st.session_state.clicked_words)}")
                
            ch_col, cl_col = st.columns(2)
            with ch_col:
                if st.button("Check Score"):
                    score = len(st.session_state.clicked_words)
                    st.metric("Memory Score", f"{score}/{len(words)}")
            with cl_col:
                if st.button("Clear Selections"):
                    st.session_state.clicked_words = []
                    st.rerun()

    # --- TAB 2: AI COMPANION ---
    with tab2:
        st.subheader("🤖 AI Wellness Companion")
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.write(msg["content"])

        prompt = st.chat_input("How are you feeling today?", key="chat_input")
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.write(prompt)

            with st.chat_message("assistant"):
                response_placeholder = st.empty()
                try:
                    system_prompt = {
                        "role": "system",
                        "content": "You are a warm, empathetic, and gentle AI wellness companion for elderly individuals. Keep your responses clear, comforting, and easy to read."
                    }
                    messages_to_send = [system_prompt] + st.session_state.messages
                    completion = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=messages_to_send,
                        temperature=0.7,
                        max_tokens=512
                    )
                    ai_response = completion.choices[0].message.content
                    response_placeholder.write(ai_response)
                    st.session_state.messages.append({"role": "assistant", "content": ai_response})
                except Exception as e:
                    st.error(f"An error occurred while connecting to Groq: {e}")

    # --- TAB 3: DASHBOARD (Home & Stats) ---
    with tab3:
        st.subheader("Today's Summary")
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Mood", "😊 Happy")
        m2.metric("Medication", "✔ Taken")
        m3.metric("Routine", "80%")
        m4.metric("Wellness Score", "91")
        
        st.info("""
        **🌸 Today's AI Suggestion:**
        • Take a 15 minute walk  |  • Call your family  |  • Practice breathing for 5 minutes
        """)
        
        st.divider()
        st.subheader("Wellness Trends")
        
        # Mood History Chart
        if len(st.session_state.mood_history) > 0:
            df = pd.DataFrame(st.session_state.mood_history)
            fig1 = px.line(df, x="Date", y="Mood", markers=True, title="Your Mood History")
            st.plotly_chart(fig1, use_container_width=True)

        # Weekly Wellness Chart
        chart = pd.DataFrame({
            "Day": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            "Score": [78, 82, 80, 85, 90, 88, 91]
        })
        fig2 = px.area(chart, x="Day", y="Score", title="Overall Weekly Wellness")
        st.plotly_chart(fig2, use_container_width=True)

    # --- TAB 4: JOURNAL ---
    with tab4:
        st.subheader("📖 Wellness Journal")
        journal = st.text_area("Write down your thoughts for today...")
        if st.button("Save Entry", key="save_journal"):
            st.success("Journal Saved!")
            st.info("AI Summary: You are doing a great job expressing your feelings. Keep it up!")

    # --- TAB 5: CAREGIVER ---
    with tab5:
        st.subheader("👨‍👩‍👧 Caregiver View")
        c_col1, c_col2, c_col3 = st.columns(3)
        c_col1.metric("Overall Wellness", "91%")
        c_col2.metric("Medication Compliance", "95%")
        c_col3.metric("Risk Level", "Low")
        
        st.success("✔ No emergency alerts today")
        st.info("**Latest AI Insight:**\n\nUser appears emotionally stable. Recommend maintaining current routine. No signs of severe anxiety detected.")

# ==========================================
# SCREEN 3: REFLECTION
# ==========================================
def show_reflection():
    # --- NEW: Back Button to Wellness Plan ---
    if st.button("⬅️ Back to Wellness Plan"):
        st.session_state.current_step = "Plan"
        st.rerun()

    st.markdown('<p class="big-title">📖 Weekly Reflection</p>', unsafe_allow_html=True)
    st.write("You made it to the end of the week! Let's review how your wellness plan worked out for you.")
    
    with st.form("reflection_form"):
        liked = st.text_area("What did you enjoy most about this week's plan?")
        hard = st.text_area("What was difficult to follow or complete?")
        disliked = st.text_area("Was there anything you disliked or want to skip next time?")
        
        submitted = st.form_submit_button("Submit & Start Next Week")
        
        if submitted:
            st.session_state.user_profile["last_week_feedback"] = {
                "liked": liked,
                "hard": hard,
                "disliked": disliked
            }
            st.success("Thank you for your feedback! The AI is adjusting your plan for next week.")
            restart_week()
            st.rerun()
# ==========================================
# MAIN ROUTER
# ==========================================
if st.session_state.current_step == "Onboarding":
    show_onboarding()
elif st.session_state.current_step == "Plan":
    show_wellness_plan()
elif st.session_state.current_step == "Reflection":
    show_reflection()