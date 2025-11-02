# file: es_test_secure.py
from elasticsearch import Elasticsearch
from dotenv import load_dotenv
import os
import json
import time


load_dotenv()

class Search:
    def __init__(self):
        
        self.es = Elasticsearch(
            os.getenv('ELASTIC_URL'),
            basic_auth=(
                os.getenv('ES_USER'),
                os.getenv('ES_PASSWORD')
            ),
            verify_certs=False
        )
        client_info = self.es.info()
        print('Connected to Elasticsearch!')
        # print(client_info.body)

        self.first_name = 'song_index'



    def create_index(self):
        # self.es.indices.delete(index=self.first_name, ignore_unavailable=True)
        self.es.indices.create(index=self.first_name, body = {
            'settings': {
                'analysis': {
                    'normalizer': {
                        'lowercase_normalizer': {
                            'type': 'custom',
                            'filter': ['lowercase']
                        }
                    }
                }
            },
            'mappings' : {
                'properties' : {
                    'title' : {'type' : 'text', 'analyzer' : 'standard', 'fields' : { 'keyword': {'type': 'keyword', 'normalizer' : 'lowercase_normalizer'}}},
                    'content' : {'type' : 'text', 'analyzer' : 'english'}
                }
            }
        })

    def insert_documents(self):
        conversion_start = time.time()
        data = []
        path_file = os.path.join('.', 'dataset')
        for file in os.listdir(path_file):
            if file.endswith(".txt"):
                title = os.path.splitext(file)[0]
                txt_path = os.path.join(path_file, file)

                # lettura contenuto file
                with open(txt_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                data.append({
                    '_index': self.first_name,
                    '_source': {
                        'title': title,
                        'content': content
                    }
                })
        conversion_end = time.time()  
        batch_size = 1000

        ##### BULK DOCUMENTS ######
        index_start = time.time()
        for i in range(0, len(data), batch_size):
            batch = data[i:i + batch_size]
            operations = []

            for document in batch:
                operations.append({'index': {'_index': self.first_name}})
                operations.append(document['_source'])
            self.es.bulk(operations=operations)

        index_end = time.time()
        print('\n' + '=' * 50)
        print('            INDEXING SUMMARY')
        print('=' * 50)
        print(f'   Documents Indexed : {len(data):>10,}')
        print(f'   Conversion Time   : {conversion_end - conversion_start:>10.3f}s')
        print(f'   Indexing Time     : {index_end - index_start:>10.3f}s')
        print('=' * 50 + '\n')

    def search(self, **query_args):
        return self.es.search(index = self.first_name, **query_args)
    

    def retrieve_document(self, id):
        return self.es.get(index=self.first_name, id=id)



 