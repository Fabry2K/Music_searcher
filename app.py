import re
from flask import Flask, render_template, request
from search import Search

app = Flask(__name__)
s = Search()

@app.get('/')
def index():
    return render_template('index.html')


@app.post('/')
def handle_search():
    query = request.form.get('query', '')
    from_ = request.form.get('from_', type=int, default=0)
    results = s.search(
        query = {
            'bool': {
                'should': [
                    {
                        # Match perfetto del titolo
                        'term': {
                            'title.keyword': {
                                'value': query,
                                'boost': 15
                            }
                        }
                    },
                    {
                        # Match parziale del titolo
                        'match_phrase': {
                            'title': {
                                'query': query,
                                'boost': 6
                            }
                        }
                    },
                    {
                        # Match parziale del titolo
                        'match': {
                            'title': {
                                'query': query,
                                'boost': 4
                            }
                        }
                    },
                    {
                    # Match perfetto nel contenuto
                        'match_phrase': {
                            'content': {
                                'query': query,
                                'boost': 13
                            }
                        }
                    },
                    # Match parziale / fuzzy
                    {
                        'match': {
                            'content': {
                                'query': query,
                                'boost': 0.5,
                                'fuzziness': 'AUTO'
                            }
                        }
                    }
                ],
                'minimum_should_match': 1
            }
        }, size=5, from_=from_

    )
    
    return render_template('index.html', results=results['hits']['hits'],
                           query=query, from_=from_,
                           total=results['hits']['total']['value'])


@app.get('/document/<id>')
def get_document(id):
    document = s.retrieve_document(id)
    title = document['_source']['title']
    paragraphs = document['_source']['content'].split('\n')
    return render_template('document.html', title=title, paragraphs=paragraphs)


