import streamlit as st
import openai
import json
import pandas as pd

# --- CONFIGURATION ---
# Yahan apni OpenAI API key dalein
openai.api_key = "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" 

st.set_page_config(page_title="DebateMate AI", page_icon="⚖️", layout="wide")
st.title("DebateMate AI ⚖️")
st.subheader("An AI-Based Argumentation Practice Tool")

# --- INITIALIZE SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "round" not in st.session_state:
    st.session_state.round = 1
if "scores_history" not in st.session_state:
    st.session_state.scores_history = []
if "debate_started" not in st.session_state:
    st.session_state.debate_started = False
if "final_report" not in st.session_state:
    st.session_state.final_report = None

# --- SIDEBAR: SETUP ---
with st.sidebar:
    st.header("Debate Setup")
    topic = st.text_input("Enter a topic:", "AI should replace teachers.")
    side = st.selectbox("Choose your side:", ["For", "Against"])
    persona = st.selectbox("Choose your AI Opponent:", ["Friendly Coach", "Tough Skeptic", "Fair Judge"])
    
    if st.button("Start New Debate", use_container_width=True):
        st.session_state.debate_started = True
        st.session_state.round = 1
        st.session_state.messages = []
        st.session_state.scores_history = []
        st.session_state.final_report = None
        
        system_prompt = f"""You are acting as a {persona} in a debate. 
        The topic is: '{topic}'. The user is arguing '{side}'. You must argue the opposite side. 
        Keep your responses concise (2-3 sentences). Always end with a follow-up question to challenge the user."""
        
        st.session_state.messages.append({"role": "system", "content": system_prompt})
        st.session_state.messages.append({"role": "assistant", "content": f"Welcome! Let's debate: '{topic}'. You are arguing {side}. I will take the opposite stance. Please make your opening argument."})
        st.rerun()

# --- MAIN CHAT INTERFACE ---
if st.session_state.debate_started:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.info(f"**Round {st.session_state.round} of 4** | Opponent: {persona} | Side: {side}")
        
        # Display chat history
        for msg in st.session_state.messages:
            if msg["role"] != "system":
                with st.chat_message(msg["role"]):
                    st.markdown(msg["content"])

        # User Input
        if st.session_state.round <= 4:
            user_input = st.chat_input("Type your argument here...")
            
            if user_input:
                # 1. Add user message
                st.session_state.messages.append({"role": "user", "content": user_input})
                
                # 2. Get AI Response
                with st.spinner("AI is thinking..."):
                    response = openai.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=st.session_state.messages,
                        temperature=0.7
                    )
                    ai_reply = response.choices[0].message.content
                    st.session_state.messages.append({"role": "assistant", "content": ai_reply})
                
                # 3. Score the user's argument (JSON)
                scoring_prompt = f"""Analyze the following argument made by a student:
                "{user_input}"
                
                Score them from 1-10 on Evidence, Reasoning, and Critical Thinking.
                Identify any logical fallacy (e.g., hasty generalization, straw man). If none, say "None".
                Provide a short tip for improvement.
                
                Respond ONLY in valid JSON format:
                {{"evidence": 5, "reasoning": 6, "critical_thinking": 4, "fallacy": "Hasty generalisation", "tip": "Name your source."}}"""

                try:
                    score_response = openai.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": scoring_prompt}],
                        response_format={ "type": "json_object" }
                    )
                    scores = json.loads(score_response.choices[0].message.content)
                    st.session_state.scores_history.append(scores)
                except Exception as e:
                    st.error(f"Scoring error: {e}")
                
                st.session_state.round += 1
                st.rerun()
        else:
            st.success("Debate complete! Check your final report.")
            if st.button("Generate Final Report"):
                # Save final report flag
                st.session_state.final_report = True
                st.rerun()

    with col2:
        st.markdown("### THIS ROUND")
        if st.session_state.scores_history:
            latest = st.session_state.scores_history[-1]
            st.metric("Evidence", f"{latest.get('evidence', 0)} / 10")
            st.metric("Reasoning", f"{latest.get('reasoning', 0)} / 10")
            st.metric("Critical Thinking", f"{latest.get('critical_thinking', 0)} / 10")
            
            if latest.get('fallacy') and latest['fallacy'] != "None":
                st.warning(f"**Flag:** {latest['fallacy']}\n\n**Tip:** {latest.get('tip', '')}")
        else:
            st.write("Scores will appear here after your first argument.")

# --- FINAL REPORT SECTION ---
if st.session_state.get("final_report"):
    st.divider()
    st.header("📊 Final Performance Report")
    
    if st.session_state.scores_history:
        # Create DataFrame for the chart
        df_data = []
        for i, score in enumerate(st.session_state.scores_history):
            df_data.append({
                "Round": f"Round {i+1}",
                "Evidence": score.get("evidence", 0),
                "Reasoning": score.get("reasoning", 0),
                "Critical Thinking": score.get("critical_thinking", 0)
            })
        
        df = pd.DataFrame(df_data).set_index("Round")
        st.bar_chart(df)
        
        st.markdown("### Strengths")
        st.write("- You maintained a clear stance throughout the debate.")
        
        st.markdown("### To Improve")
        st.write("- Focus on providing specific sources for your claims.")
        
        # Count fallacies
        fallacies = [s.get('fallacy') for s in st.session_state.scores_history if s.get('fallacy') and s.get('fallacy') != "None"]
        if fallacies:
            st.markdown("### Fallacies Caught")
            st.write(f"- {len(fallacies)} issue(s) detected: {', '.join(fallacies)}")
