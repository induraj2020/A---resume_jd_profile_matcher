from fastapi import FastAPI
import os, sys, json
from data_inserter import *
import textdistance

app = FastAPI()

MONGO_FULLPATH_CLICK_STREAM = "mongodb://localhost:27017"

@app.get("/{job_id}")
async def read_root(job_id: int, percent: float):
    DBNAME = "resume_extractor"
    COLLECTION_NAME = "jobs"
    filter = {"job_id":job_id}
    db_obj = MongoDBCommunicator(address=None, dbname=DBNAME, collection_name=COLLECTION_NAME)
    job_records = db_obj.query_documents(database=DBNAME, collection=COLLECTION_NAME, filter=filter)
    job_processed = job_records[0]['job_processed']
    hr_email = job_records[0]['hr_email']
    exp_min = job_records[0]['experience_min']
    exp_max = job_records[0]['experience_max']
    if exp_min==0 and exp_max ==0:
        exp_filter = {"experience": {"$gt": exp_min}}
        # {age: { $gt: 25, $lte: 50}}
    if exp_min==0 and exp_max>0:
        exp_filter = {"experience": {"$gt": exp_max}}
    if exp_min>0 and exp_max==0:
        exp_filter = {"experience": {"$gt": exp_max}}
    if exp_min>0 and exp_max>0:
        exp_filter = {"experience": {"$gt": exp_min, "$lte":exp_max}}

    prof_records = db_obj.query_documents(database=DBNAME, collection="profiles", filter=exp_filter)
    query_rec = set(job_processed)
    found_profiles = []
    for prof_rec in prof_records:
        prof_desc = set(prof_rec["profileDesc"])
        match = query_rec.intersection(prof_desc)
        found_percent = int(float((len(match)/len(query_rec))*100))
        # print(found_percent)
        print(textdistance.levenshtein.similarity(list(query_rec), list(prof_desc)))
        # print(textdistance.levenshtein.distance(list(query_rec), list(prof_desc)))
        if found_percent>=percent:
            found_profiles.append(prof_rec['profileId'])
    return json.dumps({"matched_profiles":found_profiles,"hr_email":hr_email})

    # print(textdistance.levenshtein.similarity(lematized_query_list, lematized_candi_list))
    # print(textdistance.levenshtein.distance(lematized_query_list, lematized_candi_list))
    # lematized_query_list = list(query_preprocesor(query))
    # lematized_candi_list = list(preprocessor(content))






