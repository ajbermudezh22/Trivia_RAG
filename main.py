import streamlit as st
from utils import process_pdf
from logic import generate_questions, validate_answer

# --- UI Layout ---

st.set_page_config(page_title="Infinite Document Trivia", layout="wide")

st.title("📚 Infinite RAG Trivia Game")
st.markdown("Upload a document, and test your knowledge!")

# Sidebar for Upload
with st.sidebar:
    st.header("Setup")
    uploaded_file = st.file_uploader("Upload PDF (max 200 pages)", type="pdf")
    
    if st.button("Reset Game"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# --- State Management ---
if "questions" not in st.session_state:
    st.session_state.questions = []
if "current_q_index" not in st.session_state:
    st.session_state.current_q_index = 0
if "score" not in st.session_state:
    st.session_state.score = 0
if "splits" not in st.session_state:
    st.session_state.splits = None
if "game_active" not in st.session_state:
    st.session_state.game_active = False
if "feedback" not in st.session_state:
    st.session_state.feedback = None

# --- Main Flow ---

if uploaded_file and st.session_state.splits is None:
    with st.spinner("Processing document..."):
        splits, _ = process_pdf(uploaded_file)
        if splits:
            st.session_state.splits = splits
            st.success(f"Processed {len(splits)} chunks!")

if st.session_state.splits:
    if not st.session_state.game_active:
        if st.button("Start New Round (10 Questions)"):
            with st.spinner("Generating questions..."):
                qs = generate_questions(st.session_state.splits, num_questions=10)
                if qs:
                    st.session_state.questions = qs
                    st.session_state.current_q_index = 0
                    st.session_state.score = 0
                    st.session_state.game_active = True
                    st.session_state.feedback = None
                    st.rerun()
    
    else:
        # Game Loop
        q_idx = st.session_state.current_q_index
        total_q = len(st.session_state.questions)
        
        if q_idx < total_q:
            q_data = st.session_state.questions[q_idx]
            
            st.progress((q_idx) / total_q, text=f"Question {q_idx + 1} of {total_q}")
            
            st.subheader(f"Question {q_idx + 1}")
            st.write(q_data['question'])
            
            # Answer Input
            user_ans = st.text_input("Your Answer:", key=f"ans_{q_idx}")
            
            if st.button("Submit Answer"):
                if user_ans:
                    validation = validate_answer(user_ans, q_data['answer'], q_data.get('context', ''))
                    st.session_state.feedback = validation
                    
                    if validation['is_correct']:
                        st.session_state.score += 1
                        st.balloons()
                    else:
                        st.error("Incorrect!")
                else:
                    st.warning("Please type an answer.")
            
            # Show Feedback and Next Button
            if st.session_state.feedback:
                validation = st.session_state.feedback
                if validation['is_correct']:
                     st.success(f"Correct! {validation['explanation']}")
                else:
                     st.info(f"The correct answer was: {q_data['answer']}")
                     st.markdown(f"**Explanation:** {validation['explanation']}")
                
                if st.button("Next Question"):
                    st.session_state.current_q_index += 1
                    st.session_state.feedback = None
                    st.rerun()
                    
        else:
            # Game Over
            st.balloons()
            st.header("Game Over!")
            st.subheader(f"Final Score: {st.session_state.score} / {total_q}")
            
            if st.button("Play Another Round"):
                st.session_state.game_active = False
                st.session_state.questions = []
                st.session_state.current_q_index = 0
                st.session_state.score = 0
                st.rerun()

else:
    st.info("Please upload a PDF document to begin.")
