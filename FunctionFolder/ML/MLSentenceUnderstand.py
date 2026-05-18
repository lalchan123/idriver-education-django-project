import nltk
import re
import os
import json
from nltk import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.sentiment.vader import SentimentIntensityAnalyzer
from nltk.corpus import wordnet
from collections import defaultdict

import spacy
from sense2vec import Sense2Vec

from FunctionFolder.UserConfig import *



# main_media_url = '/home/itbusa/idriver_education_backend'

# create synonyms
def noun_to_verb_hybrid(word):
    verbs = set()
    for syn in wordnet.synsets(word, pos=wordnet.NOUN):
        for lemma in syn.lemmas():
            for related in lemma.derivationally_related_forms():
                if related.synset().pos() == 'v':
                    verbs.add(related.name())

    # fallback heuristic if empty
    if not verbs:
        if word.endswith("tion"):
            verbs.add(word.replace("tion", "te"))  # creation → create (rough)
        elif word.endswith("ment"):
            verbs.add(word.replace("ment", ""))     # development → develop

    return list(verbs)

def get_synonyms(word):
    synonyms = set()
    for syn in wordnet.synsets(word):
        for lemma in syn.lemmas():
            synonyms.add(lemma.name().lower())
    return list(synonyms)

def get_s2v_similar(word, pos="NOUN", topn=10):
    try:
        # Load Sense2Vec
        s2v = Sense2Vec().from_disk(
            r"/home/itbusa/idriver_education_backend/FunctionFolder/ML/s2v_old"
        )
    except Exception as Error:
        print("53 Error", Error)

    key = f"{word}|{pos}"
    
    if key not in s2v:
        return []

    return [w.split("|")[0] for w, score in s2v.most_similar(key, n=topn)]



def get_synonyms_word(word):
    synonyms = set()
    for syn in wordnet.synsets(word):
        if syn.pos() == 'n':  # only nouns
            for lemma in syn.lemmas():
                synonyms.add(lemma.name().lower())
        else:
            for lemma in syn.lemmas():
                synonyms.add(lemma.name().lower())
            
    return synonyms

def build_key_map(keys):
    key_map = {}
    
    for key in keys:
        words = key.lower().split("_")
        synonyms = set(words)
        
        for word in words:
            synonyms |= get_synonyms_word(word)
        
        for syn in synonyms:
            key_map[syn] = key
    
    return key_map

def build_reverse_map(syn_dict):
    reverse = {}
    for key, synonyms in syn_dict.items():
        reverse[key.lower()] = key  # include original key
        for word in synonyms:
            reverse[word.lower()] = key
    return reverse


def understand_query(text, operation_map, field_map):
    words = text.lower().split()

    operation = None
    field = None

    for w in words:
        if w in operation_map:
            operation = operation_map[w]

        if w in field_map:
            field = field_map[w]

    return operation, field


def CompareDataKey(input_data, json_data):
    result = []
    input_data_key = set(input_data)
    for key in json_data:
        for word in input_data_key:
            if word in key.lower():  # partial match
                result.append(key)
                break  # avoid duplicate adds
    return result


def get_all_keys(obj, keys=None):
    if keys is None:
        keys = set()

    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(k)
            get_all_keys(v, keys)

    elif isinstance(obj, list):
        for item in obj:
            get_all_keys(item, keys)

    return keys


def FindOutKey(data, search_keys):
    result = {}
    for file, keys in data.items():
        matches = [k for k in keys if k in search_keys]
        if matches:
            result[file] = matches
    return result

# function to extract key-value pairs recursively
def extract_key_values(obj):
    result = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            result.setdefault(k, []).append(v)
            nested = extract_key_values(v)
            for nk, nv in nested.items():
                result.setdefault(nk, []).extend(nv)
    elif isinstance(obj, list):
        for item in obj:
            nested = extract_key_values(item)
            for nk, nv in nested.items():
                result.setdefault(nk, []).extend(nv)
    return result

def search(text):
    try:
        print("164 text", text)
        # 1. Sentence Segmentation
        sentences = sent_tokenize(text)
        print("Sentences:", sentences)

        # 2. Tokenization
        tokens = word_tokenize(text)
        print("Tokens:", tokens)

        # 3. Lowercasing
        tokens = [word.lower() for word in tokens]
        print("Lowercased:", tokens)

        # 5. Stop Word Removal
        stop_words = set(stopwords.words('english'))
        filtered_tokens = [word for word in tokens if word not in stop_words]
        print("After Stopword Removal:", filtered_tokens)

        # 6. Stemming
        stemmer = PorterStemmer()
        stemmed = [stemmer.stem(word) for word in filtered_tokens]
        print("Stemmed:", stemmed)

        # 7. Lemmatization
        lemmatizer = WordNetLemmatizer()
        lemmatized = [lemmatizer.lemmatize(word) for word in filtered_tokens]
        print("Lemmatized:", lemmatized)
        # input_lemmatized = lemmatized
        
        nvkey = []
        for ltk in lemmatized: 
            if len(noun_to_verb_hybrid(ltk)) !=0:
                nvkey.append(noun_to_verb_hybrid(ltk)[0])
        
        print("199 nvkey", nvkey)
        input_key_map = build_key_map(lemmatized)
        input_keys_list = list(input_key_map.keys())
        print("202 input_keys_list", input_keys_list)
        input_key_synonyms = {}

        for input_key in input_key_map:
            input_key_synonyms[input_key] = get_s2v_similar(input_key)

        input_sense2vec_keys_list = list(input_key_synonyms.keys())
        print("209 input_sense2vec_keys_list", input_sense2vec_keys_list)

        input_synonym_sense2vec_key_list = nvkey+input_keys_list+input_sense2vec_keys_list
        print("210 input_synonym_sense2vec_key_list", input_synonym_sense2vec_key_list)
        # Load JSON
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spx_strategy.json"
        )
        with open(fileName) as f:
            data = json.load(f)
        records = data["data"]
        json_data_keys1 = get_all_keys(records)
        
        fileName2 = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spy_strategy.json"
        )
        with open(fileName2) as f:
            data2 = json.load(f)
        records2 = data2["data"]
        json_data_keys2 = get_all_keys(records2)

        fileName3 = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spy_strategy_history.json"
        )
        with open(fileName3) as f:
            data3 = json.load(f)
        records3 = data3["data"]
        json_data_keys3 = get_all_keys(records3)

        fileName4 = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/all_strategy_history.json"
        )
        with open(fileName4) as f:
            data4 = json.load(f)
        records4 = data4["data"]
        json_data_keys4 = get_all_keys(records4)

        fileName5 = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/balance_simulation.json"
        )
        with open(fileName5) as f:
            data5 = json.load(f)
        records5 = data5["data"]
        json_data_keys5 = get_all_keys(records5)
        
        reference_json = {
            'spx_strategy.json':  list(json_data_keys1),
            'spy_strategy.json':  list(json_data_keys2),
            'spy_strategy_history.json':  list(json_data_keys3),
            'all_strategy_history.json':  list(json_data_keys4),
            'balance_simulation.json':  list(json_data_keys5),
        }
        print("267 reference_json", reference_json)
        
        json_data_normal_key = list(set(
            list(json_data_keys1) +
            list(json_data_keys2) +
            list(json_data_keys3) +
            list(json_data_keys4) +
            list(json_data_keys5)
        ))
        print("276 json_data_normal_key", json_data_normal_key)

        result=CompareDataKey(input_synonym_sense2vec_key_list, json_data_normal_key)
           
        # if len(result) == 0:

        #     json_data_normal_key_map = build_key_map(json_data_normal_key)
        #     json_data_normal_key_map_list = list(json_data_normal_key_map.keys())
        #     print("287 json_data_normal_key", json_data_normal_key)
        #     json_data_normal_key_synonyms = {}
        #     try:
        #         for json_key in json_data_normal_key:
        #             print("290")
        #             json_data_normal_key_synonyms[json_key] = get_s2v_similar(json_key)
        #             print("292 json_data_normal_key_synonyms", json_data_normal_key_synonyms)
        #     except Exception as error:
        #         print("295 error", error)
        #     print("296")
        #     json_data_normal_sense2vec_keys_list= list(json_data_normal_key_synonyms.keys())
        #     print("298", json_data_normal_sense2vec_keys_list)
        #     json_data_normal_synonym_sense2vec_key_list = json_data_normal_key_map_list+json_data_normal_sense2vec_keys_list
        #     print("300", json_data_normal_synonym_sense2vec_key_list)

           
        #     result=CompareDataKey(input_synonym_sense2vec_key_list, json_data_normal_synonym_sense2vec_key_list)
            
        #     if len(result) != 0:
        #         reference_json_key_find_out = FindOutKey(reference_json, result)
        #         final_result = {}
        #         if len(reference_json_key_find_out) !=0:
        #             for file, value in reference_json_key_find_out.items(): 
        #                 fileNameData = os.path.join(
        #                     main_media_url,
        #                     "media/upload_file/investing/json/"+file
        #                 )
        #                 with open(fileNameData) as f:
        #                     data = json.load(f)
        #                 # record_data = data[file.split('.')[0]]
        #                 record_data = data['data']
        #                 # extract all key-values
        #                 all_kv = extract_key_values(record_data)
        #                 for file, keys in reference_json_key_find_out.items():
        #                     matched = {}
        #                     for k in keys:
        #                         if k in all_kv:
        #                             matched[k] = all_kv[k]
        #                     if matched:
        #                         final_result[file] = matched

        #             return final_result, True, "ML Sentence Understanding data successfully return"
        #         else:
        #             return [], False, "No data found"
        #     else:
        #         return [], False, "No data found"
        if len(result) != 0:
            reference_json_key_find_out = FindOutKey(reference_json, result)
            print("333 reference_json_key_find_out", reference_json_key_find_out)
            final_result = {}
            if len(reference_json_key_find_out) !=0:
                for file, value in reference_json_key_find_out.items(): 
                    fileNameData = os.path.join(
                        main_media_url,
                        "media/upload_file/investing/json/"+file
                    )
                    print("337 fileNameData", fileNameData)
                    with open(fileNameData) as f:
                        data = json.load(f)
                        print("344 data", data)
                    # record_data = data[file.split('.')[0]]
                    record_data = data['data']
                    print("346 record_data", record_data)
                    # extract all key-values
                    all_kv = extract_key_values(record_data)
                    for file, keys in reference_json_key_find_out.items():
                        matched = {}
                        for k in keys:
                            if k in all_kv:
                                matched[k] = all_kv[k]
                        if matched:
                            final_result[file] = matched

                return str(final_result), True, "ML Sentence Understanding data successfully return"
            else:
                return [], False, "No data found"
        else:
            return [], False, "No data found"
    except Exception as err:
        print("331 err", err)

#Test
# while True:
#     user_input = input("Search: ")
#     data, result, message = search(user_input)
#     print("332 data, result, message", data, result, message)

def MLSentenceUnderstandingAPIFunctionLogic(input_text):
    try:
        print("332 MLSentenceUnderstandingAPIFunctionLogic")
        # nltk.download('all')
        data, result, message = search(input_text)
        print("332 data, result, message", data, result, message)

        return data, result, message
    except:
        return [], False, "No Data Found"
