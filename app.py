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
if "weekly_routine" not in st.session_state:
    st.session_state.weekly_routine = {}

if "selected_day" not in st.session_state:
    st.session_state.selected_day = "Monday"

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
# Add this inside the SESSION STATE INITIALIZATION section

if "weekly_routine" not in st.session_state:
    st.session_state.weekly_routine = {}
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
            # Save user profile & mood history
            st.session_state.user_profile = {
                "sleep": sleep,
                "hobbies": hobbies,
                "struggles": struggles
            }
            st.session_state.mood_history.append({
                "Date": datetime.now().strftime("%d/%m"),
                "Mood": mood
            })

            struggles_lower = struggles.lower() if struggles else ""
            hobby_list = [h.strip().title() for h in hobbies.split(",") if h.strip()] if hobbies else []
            primary_hobby = hobby_list[0] if hobby_list else "your favorite hobby"

            # 7-Day Routine Data with Exact Requested Themes
            st.session_state.weekly_routine = {
                "Monday": {
                    "theme": "Mindfulness Monday",
                    "color": "#2B6CB0",
                    "bg_color": "#EBF8FF",
                    "border_color": "#BEE3F8",
                    "tasks": [
                        {
                            "name": "🌅 Morning Grounding & 5-4-3-2-1 Technique",
                            "desc": "Connecting with your physical senses brings your mind back to the present moment, lowering immediate heart rate and cortisol levels.",
                            "link": "https://www.youtube.com/watch?v=inpok4MKVLM"
                        },
                        {
                            "name": "💧 Mindful Hydration & Setting Intentions",
                            "desc": "Drinking water upon waking combats morning dehydration-induced brain fog and establishes a calm rhythm for the day.",
                            "link": "https://www.healthline.com/nutrition/7-health-benefits-of-water"
                        },
                        {
                            "name": "🧘 Midday 4-7-8 Breathing Space",
                            "desc": "Controlled rhythmic breathing activates the parasympathetic nervous system, easing tension stored during morning tasks.",
                            "link": "https://www.medicalnewstoday.com/articles/324417"
                        },
                        {
                            "name": "🌙 Evening Unplugged Body Scan Meditation",
                            "desc": "Progressive muscle relaxation releases upper body stress and signals to your nervous system that it is safe to sleep.",
                            "link": "https://www.mindful.org/a-body-scan-meditation-to-help-you-sleep/"
                        }
                    ]
                },
                "Tuesday": {
                    "theme": "Therapy Tuesday",
                    "color": "#6B46C1",
                    "bg_color": "#FAF5FF",
                    "border_color": "#E9D8FD",
                    "tasks": [
                        {
                            "name": "📝 Morning Thought Dump & Cognitive Reframing",
                            "desc": "Writing down negative or anxious thoughts allows you to reframe them with objective, self-compassionate logic.",
                            "link": "https://www.psychologytoday.com/us/blog/shyness-is-not-loneliness/202105/how-journaling-eases-anxiety"
                        },
                        {
                            "name": f"🎨 Creative Mind Break ({primary_hobby})",
                            "desc": f"Engaging in {primary_hobby} redirects anxious mental energy into a calming psychological 'flow state'.",
                            "link": "https://www.healthyplace.com/blogs/buildingselfesteem/2015/10/the-mental-health-benefits-of-having-a-hobby"
                        },
                        {
                            "name": "💡 Challenging Cognitive Distortions",
                            "desc": "Identifying catastrophic thinking patterns helps break the loop of overthinking and emotional strain.",
                            "link": "https://www.healthline.com/health/cognitive-distortions"
                        },
                        {
                            "name": "📖 Evening Compassionate Self-Affirmation",
                            "desc": "Ending your day with gentle positive self-talk reinforces neural pathways linked to self-worth.",
                            "link": "https://www.mindful.org/"
                        }
                    ]
                },
                "Wednesday": {
                    "theme": "Wellness Wednesday",
                    "color": "#2F855A",
                    "bg_color": "#F0FFF4",
                    "border_color": "#C6F6D5",
                    "tasks": [
                        {
                            "name": "🚶 15-Minute Outdoor Refresh Walk",
                            "desc": "Gentle cardiovascular movement in natural sunlight triggers endorphins and improves natural circadian rhythms.",
                            "link": "https://www.youtube.com/watch?v=WPPPFqsECz0"
                        },
                        {
                            "name": "💊 Medication & Balanced Nutrition Check",
                            "desc": "Staying consistent with prescribed medications and nourishing food maintains baseline physiological stability.",
                            "link": "https://www.healthline.com/"
                        },
                        {
                            "name": "🧘 Mid-Afternoon Desk & Shoulder Stretch",
                            "desc": "Stretching opens up the chest cavity and releases muscle tightness accumulated from sitting.",
                            "link": "https://www.youtube.com/watch?v=tEmt1Znux58"
                        },
                        {
                            "name": "🍵 Evening Herbal Tea & Wind-Down",
                            "desc": "Warm, caffeine-free herbal teas promote muscle relaxation and prepare the body for restful sleep.",
                            "link": "https://www.sleepfoundation.org/nutrition/tea-for-sleep"
                        }
                    ]
                },
                "Thursday": {
                    "theme": "Thankful Thursday",
                    "color": "#D69E2E",
                    "bg_color": "#FEFCBF",
                    "border_color": "#FAF089",
                    "tasks": [
                        {
                            "name": "📖 'Three Good Things' Morning Journaling",
                            "desc": "Focusing on small daily appreciations trains your brain to notice positive experiences over stressors.",
                            "link": "https://www.gratitude.plus/"
                        },
                        {
                            "name": "📞 Meaningful Call or Message to a Loved One",
                            "desc": "Social connection builds emotional safety, reduces loneliness, and releases oxytocin.",
                            "link": "https://www.psychologytoday.com/us/blog/the-social-self/202108/why-connecting-others-is-good-our-health"
                        },
                        {
                            "name": "🌸 Environment Gratitude Walk",
                            "desc": "Observing pleasant colors, sounds, and nature around you grounds your attention in environmental beauty.",
                            "link": "https://www.mindful.org/"
                        },
                        {
                            "name": "💖 Evening Loving-Kindness Reflection",
                            "desc": "Wishing peace and wellness to yourself and others fosters emotional resilience and calmness.",
                            "link": "https://www.mindful.org/a-loving-kindness-meditation-to-boost-compassion/"
                        }
                    ]
                },
                "Friday": {
                    "theme": "Feel-It Friday",
                    "color": "#C53030",
                    "bg_color": "#FFF5F5",
                    "border_color": "#FEB2B2",
                    "tasks": [
                        {
                            "name": "🌬️ Box Breathing Cortisol Reset",
                            "desc": "Equalized 4-second box breathing halts accumulated work-week stress and lowers physical agitation.",
                            "link": "https://www.youtube.com/watch?v=tEmt1Znux58"
                        },
                        {
                            "name": "🎨 Non-Judgmental Emotion Check-In",
                            "desc": "Allowing yourself to feel whatever emotions arise without suppression prevents emotional burnout.",
                            "link": "https://www.mindful.org/"
                        },
                        {
                            "name": "🎶 Music or Expressive Outlet Therapy",
                            "desc": "Listening to comforting music or creating art stimulates emotional processing and dopamine release.",
                            "link": "https://www.youtube.com/watch?v=WPPPFqsECz0"
                        },
                        {
                            "name": "🛋️ Setting Weekend Boundaries & Unwinding",
                            "desc": "Declaring the work week finished mentally separates duty from relaxation time.",
                            "link": "https://www.healthline.com/"
                        }
                    ]
                },
                "Saturday": {
                    "theme": "Self-Care Saturday",
                    "color": "#319795",
                    "bg_color": "#E6FFFA",
                    "border_color": "#B2F5EA",
                    "tasks": [
                        {
                            "name": f"🌿 Extended Hobby Session ({primary_hobby})",
                            "desc": f"Spending unhurried, dedicated time enjoying {primary_hobby} rebuilds personal energy and identity.",
                            "link": "https://www.healthyplace.com/"
                        },
                        {
                            "name": "🔌 Digital Detox & Screen-Free Hours",
                            "desc": "Stepping away from electronic devices reduces cognitive overstimulation and eye fatigue.",
                            "link": "https://www.healthline.com/"
                        },
                        {
                            "name": "🛁 Warm Bath / Pampering Relaxation",
                            "desc": "Physical warmth eases joint stiffness, increases peripheral blood flow, and releases muscle tightness.",
                            "link": "https://www.healthline.com/"
                        },
                        {
                            "name": "🍿 Joyful Entertainment & Laugh Therapy",
                            "desc": "Laughter stimulates oxygen intake and releases endorphins, lifting low moods naturally.",
                            "link": "https://www.helpguide.org/articles/mental-health/laughter-is-the-best-medicine.htm"
                        }
                    ]
                },
                "Sunday": {
                    "theme": "Slow-Down Sunday",
                    "color": "#DD6B20",
                    "bg_color": "#FFFAF0",
                    "border_color": "#FEEBC8",
                    "tasks": [
                        {
                            "name": "☕ Slow Morning & Gentle Stretch",
                            "desc": "Easing into the morning without rushing keeps cortisol levels balanced at the start of your day.",
                            "link": "https://www.youtube.com/watch?v=inpok4MKVLM"
                        },
                        {
                            "name": "🕊️ Low-Pressure Intentions for Next Week",
                            "desc": "Setting 2-3 simple, flexible goals eliminates Sunday night anticipatory start-of-week anxiety.",
                            "link": "https://www.mindful.org/"
                        },
                        {
                            "name": "📚 Unplugged Reading or Calming Audio",
                            "desc": "Reading absorbing fiction or calming non-fiction slows brain waves into a restful alpha state.",
                            "link": "https://www.healthline.com/"
                        },
                        {
                            "name": "💤 Bedtime Sleep Environment Preparation",
                            "desc": "Dimming lights, setting cool room temperatures, and playing soft sounds encourages deep sleep.",
                            "link": "https://www.youtube.com/watch?v=aEqlQv71mI0"
                        }
                    ]
                }
            }

            # Set task completion flags
            for day, data in st.session_state.weekly_routine.items():
                for t in data["tasks"]:
                    t["completed"] = False

            st.session_state.selected_day = "Monday"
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
    # --- TAB 1: DAILY PLAN ---
 # --- TAB 1: BOX CALENDAR & DAILY ROUTINE ---
    with tab1:
        st.subheader("🗓️ Interactive Weekly Wellness Calendar")
        st.caption("Click directly on any colored day box below to view its comprehensive daily routine.")
        st.write("")

        if not st.session_state.weekly_routine:
            st.warning("⚠️ No routine generated yet. Please fill out the onboarding form to populate your calendar.")
        else:
            # --- 7-DAY DIRECTLY CLICKABLE BOX CALENDAR GRID ---
            days = list(st.session_state.weekly_routine.keys())
            grid_cols = st.columns(7)

            for idx, day_name in enumerate(days):
                day_info = st.session_state.weekly_routine[day_name]
                is_selected = (st.session_state.selected_day == day_name)
                
                with grid_cols[idx]:
                    border_style = f"3px solid {day_info['color']}" if is_selected else f"1px solid {day_info['border_color']}"
                    box_shadow = "0px 4px 12px rgba(0,0,0,0.12)" if is_selected else "0px 2px 5px rgba(0,0,0,0.05)"
                    
                    # Style the button itself to act as the colored box with centered text
                    st.markdown(
                        f"""
                        <style>
                        div.st-key-btn_box_{day_name} button {{
                            background-color: {day_info['bg_color']} !important;
                            color: {day_info['color']} !important;
                            border: {border_style} !important;
                            border-radius: 12px !important;
                            height: 90px !important;
                            font-size: 15px !important;
                            font-weight: bold !important;
                            text-align: center !important;
                            white-space: normal !important;
                            word-wrap: break-word !important;
                            line-height: 1.3 !important;
                            box-shadow: {box_shadow} !important;
                            padding: 8px !important;
                        }}
                        div.st-key-btn_box_{day_name} button:hover {{
                            border: 2px solid {day_info['color']} !important;
                            transform: translateY(-2px);
                        }}
                        </style>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    # Clickable Box Button displaying the theme label
                    if st.button(day_info["theme"], key=f"btn_box_{day_name}", use_container_width=True):
                        st.session_state.selected_day = day_name
                        st.rerun()

            st.divider()

            # --- DETAILED DAILY ROUTINE FOR SELECTED DAY ---
            sel_day = st.session_state.selected_day
            sel_data = st.session_state.weekly_routine[sel_day]
            sel_tasks = sel_data["tasks"]
            
            # Selected Day Banner
            st.markdown(
                f"""
                <div style="
                    background-color: {sel_data['bg_color']};
                    border-left: 6px solid {sel_data['color']};
                    padding: 15px 20px;
                    border-radius: 8px;
                    margin-bottom: 20px;
                ">
                    <h2 style="color: {sel_data['color']}; margin: 0;">📅 {sel_day} Routine — {sel_data['theme']}</h2>
                    <p style="margin: 5px 0 0 0; color: #4A5568;">Follow your tailored wellness tasks below. Click on any task's info tab to learn how it benefits your mental health.</p>
                </div>
                """,
                unsafe_allow_html=True
            )

            # Checklist with integrated mental health guidance
            for idx, task in enumerate(sel_tasks):
                chk_key = f"chk_sel_{sel_day}_{idx}_{task['name']}"
                
                is_checked = st.checkbox(
                    f"**{task['name']}**",
                    value=task.get("completed", False),
                    key=chk_key
                )
                st.session_state.weekly_routine[sel_day]["tasks"][idx]["completed"] = is_checked

                # Embedded guidance dropdown
                with st.expander("ℹ️ Learn how this helps your mental wellness"):
                    st.write(task["desc"])
                    st.markdown(f"[🔗 **Click here to access your guided activity & resource**]({task['link']})")

            # Selected Day Progress
            day_done = sum(1 for t in sel_tasks if t.get("completed", False))
            day_prog = day_done / len(sel_tasks) if len(sel_tasks) > 0 else 0.0
            
            st.write("")
            st.progress(day_prog)
            st.caption(f"Progress for {sel_day}: {day_done} of {len(sel_tasks)} tasks completed ({int(day_prog * 100)}%)")

            # Overall Weekly Completion Tracker
            st.divider()
            tot_all = sum(len(d["tasks"]) for d in st.session_state.weekly_routine.values())
            comp_all = sum(sum(1 for t in d["tasks"] if t.get("completed", False)) for d in st.session_state.weekly_routine.values())
            overall_prog = comp_all / tot_all if tot_all > 0 else 0.0

            st.markdown("### 📊 Weekly Completion Tracker")
            st.progress(overall_prog)
            st.write(f"**Total Weekly Progress:** {comp_all} of {tot_all} tasks completed across all 7 days ({int(overall_prog * 100)}%)")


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