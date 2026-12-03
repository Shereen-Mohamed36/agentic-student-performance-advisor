import os, json
from pathlib import Path
import joblib
import pandas as pd
from dotenv import load_dotenv
from langchain_core.tools import tool

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / '.env')

def fail(name, code, message):
    return {'status':'error','tool':name,'error':code,'message':message}

@tool
def predict_performance(hours_studied: float, previous_scores: float, sleep_hours: float) -> dict:
    """Predict Performance Index (0-100) using the saved linear regression model.

    Requires Hours Studied, Previous Scores and Sleep Hours. Does not predict G3.
    """
    values={'Hours Studied':hours_studied,'Previous Scores':previous_scores,'Sleep Hours':sleep_hours}
    if not (0<=hours_studied<=24 and 0<=previous_scores<=100 and 0<=sleep_hours<=24):
        return fail('predict_performance','INVALID_INPUT','Hours and sleep: 0-24; previous scores: 0-100.')
    path=ROOT/'models/performance_regression.joblib'
    if not path.is_file():
        return fail('predict_performance','MODEL_MISSING','Model artifact is missing.')
    try:
        saved=joblib.load(path)  # load only a trusted locally created artifact
        row=pd.DataFrame([values],columns=saved['features'])
        prediction=float(saved['model'].predict(row)[0])
        warnings=[f'{k} outside training range' for k,v in values.items() if not saved['ranges'][k][0]<=v<=saved['ranges'][k][1]]
        return {'status':'success','tool':'predict_performance','data':{'predicted_performance_index':round(max(0,min(100,prediction)),2),'target':saved['target'],'inputs':values},'warnings':warnings}
    except Exception as exc:
        return fail('predict_performance','MODEL_FAILURE',f'Prediction failed ({type(exc).__name__}).')

@tool
def search_study_guides(question: str, top_k: int = 3) -> dict:
    """Retrieve semantically relevant study advice from the existing ChromaDB study_guides collection.

    Returns passage content and source metadata from the team's Phase-1 retrieval function.
    """
    if not question.strip() or not (1<=top_k<=10):
        return fail('search_study_guides','INVALID_INPUT','Supply a question and top_k from 1 to 10.')
    try:
        from phase1.chroma.study_db import retrieve_passages
        passages=retrieve_passages(question,top_k=top_k)
        return {'status':'success' if passages else 'not_found','tool':'search_study_guides','data':{'count':len(passages),'passages':passages}}
    except Exception as exc:
        return fail('search_study_guides','CHROMA_FAILURE',f'Check ChromaDB and embedding runtime ({type(exc).__name__}).')

@tool
def query_course_graph(search_term: str) -> dict:
    """Query Neo4j for course prerequisites, topics and recommended learning resources.

    Searches course names or course codes; uses REQUIRES, COVERS and RECOMMENDED_RESOURCE.
    """
    if not search_term.strip():
        return fail('query_course_graph','INVALID_INPUT','Enter a course name or course code.')
    if not os.getenv('NEO4J_PASSWORD'):
        return fail('query_course_graph','NEO4J_NOT_CONFIGURED','Set NEO4J_PASSWORD in .env and restart kernel.')
    try:
        from phase1.neo4j_tool import query_course_graph as original_query
        result=json.loads(original_query(search_term))
        if result.get('status')=='error':
            return fail('query_course_graph','NEO4J_FAILURE','Check Neo4j connection, credentials and graph schema.')
        return {'status':result.get('status','success'),'tool':'query_course_graph','data':result}
    except Exception as exc:
        return fail('query_course_graph','NEO4J_FAILURE',f'Graph query failed ({type(exc).__name__}).')

tools=[predict_performance,search_study_guides,query_course_graph]
tools_by_name={t.name:t for t in tools}
