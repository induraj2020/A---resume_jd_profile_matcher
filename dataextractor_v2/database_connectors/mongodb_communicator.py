from pymongo.errors import BulkWriteError
import json
import pymongo
from environment_variables import *
import sys
sys.path.insert(1, '/home/ubuntu/project')


class MongoDBCommunicator():
    def __init__(self, address=None, tlsCAFile=None, user=None, password=None, dbname=None, collection_name=None, **kwargs):
        # Todo: check the tlsCAFile connection (generate .pem file) with Aws and incorporate it
        if "mongo_cloud" in kwargs.keys():
            if kwargs['mongo_cloud'] == True:
                self.client = pymongo.MongoClient(mongo_cloud_address)
            else:
                self.client = pymongo.MongoClient(MONGO_FULLPATH_CLICK_STREAM)
        try:
            if (dbname in list(self.client.list_database_names())) and (collection_name in list(self.client[DBNAME].list_collection_names())):
                self.dbName = dbname
                self.collectionName = collection_name
            else:
                raise NameError('Database not found, create one')
        except pymongo.errors.OperationFailure as e:
            if(str(e) == "Authentication failed"):
                raise ValueError(
                    "Incorrect username/password to connect to mongodb")
            else:
                raise ValueError("check connection address")
        print("MongoDB connection suceeded")

    def __del__(self):
        try:
            self.client.close()
        except AttributeError:
            pass

    @staticmethod
    def get_credentials_file(filepath):
        file = json.load(open(filepath, "r"))
        address = file["address"]
        tlsCAFile = file["tlsCAFile"]
        user = file["user"]
        password = file["password"]
        return address, tlsCAFile, user, password

    def get_credentials(file=False):
        if file:
            filepath = MONGO_CREDENTIAL_FILE_PATH
            while True:
                try:
                    file = json.load(open(filepath, "rb"))
                    break
                except FileNotFoundError:
                    filepath = input(
                        "File not found, please enter a correct path")
            address, tlsCAFile, user, password = MongoDBCommunicator.get_credentials_file(
                filepath)
        else:
            address = input("Enter address of the server: ")
            tlsCAFile = input("Enter filepath of the certificate file: ")
            user = input("Enter database user name: ")
            password = input("Enter database user password: ")
        return address, tlsCAFile, user, password

    def insert_single_document(self, database, collection, document):
        collection = self.client[database][collection]
        return collection.insert_one(document)

    def insert_multi_document(self, database, collection, *docs):
        collection = self.client[database][collection]
        return collection.insert_many(docs)

    # Todo write code for updating single document or multiple documents (if necessary)
    # Todo distinct records finder
    # Todo delete Database
    # Todo delete collection name

    def query_documents(self, database, collection, filter=None, projection=None, sort=None, min=None, max=None,
                        limit=0, comment=None, **kwargs):
        collection = self.client[database][collection]
        args = {}
        if filter is not None:
            args["filter"] = filter
        if projection is not None:
            args["projection"] = projection
        if sort is not None:
            args["sort"] = sort
        if min is not None:
            args["min"] = min
        if max is not None:
            args["max"] = max
        if comment is not None:
            args["comment"] = comment
        if limit is not None:
            args["limit"] = limit
        return list(collection.find(**args))


if __name__ == '__main__':
    address, tlsCAFile, user, password = MongoDBCommunicator.get_credentials(
        file=True)  # Todo pass in these return variables as defalult in below line
    db_obj = MongoDBCommunicator(address=ADDRESS, tlsCAFile=None, user=USERNAME_DB, password=PASS,
                                 dbname=DBNAME, collection_name=COLLECTION_NAME_CLICK_STREAM, mongo_cloud=USE_MONGO_CLOUD)
