import random
import streamlit as st
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from utils import get_llm
from models import TriviaQuiz, AnswerValidation
import json

def generate_questions(splits, num_questions=10):
    """
    Selects random chunks from the document and generates questions.
    """
    llm = get_llm()
    
    # Randomly select chunks to ensure coverage/randomness
    # We select enough text to generate 10 questions. 
    # Let's pick 3-5 random chunks.
    if len(splits) < 5:
        selected_docs = splits
    else:
        selected_docs = random.sample(splits, k=min(len(splits), 5))
    
    context_text = "\n\n".join([doc.page_content for doc in selected_docs])
    
    # Prompt for JSON generation
    parser = JsonOutputParser(pydantic_object=TriviaQuiz)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a trivia master. Generate {num_questions} trivia questions based STRICTLY on the provided text. "
                   "Provide the output as a JSON object with a list of questions, where each item has 'question', 'answer', and 'context' fields. "
                   "Keep answers concise."),
        ("user", "Text:\n{context}\n\n{format_instructions}")
    ])
    
    chain = prompt | llm | parser
    
    try:
        result = chain.invoke({
            "num_questions": num_questions,
            "context": context_text,
            "format_instructions": parser.get_format_instructions()
        })
        return result['questions']
    except Exception as e:
        st.error(f"Error generating questions: {e}")
        return []

def validate_answer(user_answer, correct_answer, context):
    """
    Uses LLM to check if the user's answer is semantically correct.
    """
    llm = get_llm()
    parser = JsonOutputParser(pydantic_object=AnswerValidation)
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a lenient grade-school teacher grading a quiz. "
                   "Determine if the student's USER_ANSWER is factually correct based on the REFERENCE_ANSWER and CONTEXT. "
                   "Ignore typos, capitalization, and minor grammatical errors. "
                   "If the user's answer contains the core correct value or concept, mark it as correct, even if it is incomplete or missing units (e.g., '3' instead of '3 years'). "
                   "Be generous. If the intent is clear, accept it. "
                   "Respond with a JSON object: {{'is_correct': boolean, 'explanation': string}}."),
        ("user", "CONTEXT: {context}\nREFERENCE_ANSWER: {correct_answer}\nUSER_ANSWER: {user_answer}\n\n{format_instructions}")
    ])
    
    chain = prompt | llm | parser
    
    try:
        response = chain.invoke({
            "context": context,
            "correct_answer": correct_answer,
            "user_answer": user_answer,
            "format_instructions": parser.get_format_instructions()
        })
        return response
    except Exception as e:
        # Fallback to fuzzy string matching if LLM fails
        u_ans = user_answer.lower().strip()
        c_ans = correct_answer.lower().strip()
        
        # Check for exact match or containment (if answer is short, containment is risky, but better than strict equality for "2" vs "at least 2")
        is_correct = (u_ans == c_ans) or (u_ans in c_ans and len(u_ans) > 2) or (c_ans in u_ans)
        
        explanation = f"Fallback check (Error: {str(e)}). Expected: {correct_answer}"
        return {"is_correct": is_correct, "explanation": explanation}
