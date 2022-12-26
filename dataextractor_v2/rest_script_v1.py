from fastapi import FastAPI
import os, sys, json, textdistance
from data_inserter import *
from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI()

# preprocessing by either TFIDF or CountVectorizer
t_vectorizer = TfidfVectorizer()
# c_vectorizer = CountVectorizer()

# mongodb server path -> this path is designed to work with local mongodb
MONGO_FULLPATH_CLICK_STREAM = "mongodb://localhost:27017"

@app.get("/{job_id}")
async def read_root(job_id: int, percent: float):
    """
    :objective: get jobID from front end, query db for jobDesc of jobId. with the jobDesc make a comparison with each profile
    :param job_id:
    :param percent: use the percent to compare as which profile has matching percentage above the given percent
    :return:
    """
    DBNAME = "resume_extractor"
    COLLECTION_NAME = "jobs"
    filter = {"job_id":job_id}
    db_obj = MongoDBCommunicator(address=None, dbname=DBNAME, collection_name=COLLECTION_NAME)
    job_records = db_obj.query_documents(database=DBNAME, collection=COLLECTION_NAME, filter=filter)
    if len(job_records)!=0:
        job_desc = job_records[0]['job_processed']
        hr_email = job_records[0]['hr_email']
        exp_min = job_records[0]['experience_min']
        exp_max = job_records[0]['experience_max']
        if exp_min==0 and exp_max ==0:
            exp_filter = {"experience": {"$gt": exp_min}}
        if exp_min==0 and exp_max>0:
            exp_filter = {"experience": {"$gt": exp_max}}
        if exp_min>0 and exp_max==0:
            exp_filter = {"experience": {"$gt": exp_max}}
        if exp_min>0 and exp_max>0:
            exp_filter = {"experience": {"$gt": exp_min, "$lte":exp_max}}

        prof_records = db_obj.query_documents(database=DBNAME, collection="profiles", filter=exp_filter)
        print("total profiles found:  {}".format(len(prof_records)))

        found_profiles = []
        for prof_rec in prof_records:
            profile_desc = prof_rec['profileDesc']
            Match_Test = [job_desc, profile_desc]
            tf_matrix = t_vectorizer.fit_transform(Match_Test)
            # c_matrix =  c_vectorizer.fit_transform(Match_Test)
            t_MatchPercentage = cosine_similarity(tf_matrix)[0][1] * 100
            # t_MatchPercentage = round(t_MatchPercentage)
            # c_MatchPercentage = cosine_similarity(c_matrix)[0][1] * 100
            # c_MatchPercentage = round(c_MatchPercentage)
            # print("t-per {} - c-per {}".format(t_MatchPercentage,c_MatchPercentage))
            if t_MatchPercentage>=percent:
                found_profiles.append(prof_rec['profileId'])
        return json.dumps({"matched_profiles":found_profiles,"hr_email":hr_email})
    else:
        return "invalid jobID"





