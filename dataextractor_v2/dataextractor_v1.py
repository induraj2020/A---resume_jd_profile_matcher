import os, sys, re, tika
import pandas as pd

tika.initVM()
from tika import parser
import nltk
# nltk.download()
from nltk.tokenize import RegexpTokenizer
from nltk.stem import WordNetLemmatizer,PorterStemmer
from nltk.corpus import stopwords
import textdistance
from data_inserter import  *
from nltk.corpus import words


lemmatizer = WordNetLemmatizer()
stemmer = PorterStemmer()

def finalprocessor(processed_text):
    processed_text = processed_text.replace("\n", "")
    processed_text = processed_text.replace("_", "")
    processed_text = re.sub(' +', ' ', processed_text)
    text = processed_text.lower()
    text = re.sub(r'\n+', '\n', text)  ## removing one or more lines
    text = text.replace("\r", "\n").replace("\t", " ")
    pat = r'[^a-zA-z0-9.,@!?/:;\"\'\s]'
    text = re.sub(pat, '', text)
    text = re.sub('[0-9]+', '', text)  ## removing numbers
    text = re.sub(r'(?:jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)', '', text)
    text = re.sub(r'(?:january|february|march|april|may|june|july|august|sept|october|november|december)', '', text)
    text = text.strip()
    return text

def final_jobs_desc_exp_extractor(text):
    ## This function extracts experience given in the job description
    total_experience = re.findall(r"(\d\s?\-?\s?\d?\s?\+?ye?a?r?s?)", text, re.IGNORECASE)
    if len(total_experience) != 0:
        total_experience = re.sub(r"(ye?a?r?s?)", '', total_experience[0]).replace(" ", "")
        total_experience_min = float(total_experience[0])
        try:
            total_experience_max = float(total_experience[1])
        except Exception as e:
            total_experience_max = float(0)
    else:
        total_experience_max = float(0)
        total_experience_min = float(0)
    return total_experience_max, total_experience_min

def preprocess_profile_of_db():
    """
    objective: open the pdfs in the given location, extract the data and store as new column in the profiles collection
    :return:
    """
    COLLECTION_NAME = "profiles"
    DBNAME = "resume_extractor"
    db_obj = MongoDBCommunicator(address=None, dbname=DBNAME, collection_name=COLLECTION_NAME)
    all_prof_rec = db_obj.query_documents(DBNAME, COLLECTION_NAME)
    for each_rec in all_prof_rec:
        pdf_path = each_rec['resumeLocation']
        experience = re.findall(r"\d+y_\d+m", pdf_path, re.IGNORECASE)
        if len(experience)!=0:
            experience = experience[0].replace('y','').replace('m','').replace('_','.')
        experience = float(experience)
        prof_id = each_rec['profileId']
        file_path = pdf_path.replace("\\", "/")
        file_type = file_path.split('.')[-1]
        if file_type=="pdf":
            parsed_pdf = parser.from_file(file_path)
            content = parsed_pdf['content']
        elif file_type == 'docx':
            doc = docx.Document(file_path)
            fullText = []
            for para in doc.paragraphs:
                fullText.append(para.text)
            content = ' '.join(fullText)
        content = finalprocessor(content)
        db_obj.update_record(database=DBNAME, collection="profiles", id=prof_id, processed_list=content, experience=experience)

def preprocess_jobs_of_db():
    """
    objective: for each job description in the jobs collection, process contents, extract experience max, min and store as new column
    :return:
    """
    COLLECTION_NAME = "jobs"
    DBNAME = "resume_extractor"
    db_obj = MongoDBCommunicator(address=None, dbname=DBNAME, collection_name=COLLECTION_NAME)
    all_jobs_rec = db_obj.query_documents(DBNAME, COLLECTION_NAME)
    for each_rec in all_jobs_rec:
        job_id = each_rec['job_id']
        job_desc = each_rec['job_desc']
        content = finalprocessor(job_desc)
        experience_max, experience_min =  final_jobs_desc_exp_extractor(job_desc)
        db_obj.update_record(database=DBNAME, collection="jobs", id=job_id, processed_list=content, experience=None, experience_max=experience_max, experience_min=experience_min)

def main():
    preprocess_profile_of_db()
    preprocess_jobs_of_db()

if __name__ == "__main__":
    main()