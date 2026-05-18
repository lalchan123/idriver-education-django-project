import json
import os
import csv
import pandas as pd
import numpy as np
import requests
import yfinance as yf
from pandas_datareader import data as pdr
from itertools import product

# Rest Framework Import
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated,IsAdminUser,AllowAny
from rest_framework.response import Response
from django.http import HttpResponse, JsonResponse
from rest_framework.exceptions import APIException
from rest_framework.renderers import JSONRenderer
from rest_framework.views import *

from courseapp.models import *

import asyncio
import random

from courseapp.helpers import *
from FunctionFolder.UserConfig import *
from FunctionFolder.ML.MLSentenceUnderstand import *
# global function
from FunctionFolder.WrapperFunc import *
# from FunctionFolder.DynamicGlobalFunction import *

from accountapp.threePointerd3Minp import *
from accountapp.MainPointerCalculation import *

def generate_unique_random_number():
    # Get the current time in seconds since the Epoch
    current_time = int(time.time() * 1000)  # Multiply by 1000 to include milliseconds
    
    # Generate a random number
    random_number = random.randint(0, 99999)
    
    # Combine the current time with the random number to ensure uniqueness
    unique_random_number = int(f"{current_time}{random_number}")
    
    return unique_random_number

def generateOTP():
    digits = "0123456789"
    OTP = ""
    for i in range(8) :
        OTP += digits[math.floor(random.random() * 10)]
 
    return OTP 

def CurrentTimeStand():
    ct = datetime.now()
    return ct     

def write_json(new_data, filename, key):
    with open(filename, 'r+') as file:
        file_data = json.load(file)
        file_data[key].append(new_data)
        file.seek(0)
        json.dump(file_data, file, indent=4)


def DynamicTableData(data):
    try: 
        # print("54 data", data)
        sections = {}
        items = []
        refId = []

        for k in data:
            refId.append(k.table_ref_id) 
        # print("76 refId", refId)                      
        refId = list(set(refId))
        # print("78 refId", refId)
        for m in refId:
            for i in data:
                # print("81 i.table_ref_id==m", i.table_ref_id, m)
                if i.table_ref_id==m:
                    sections[i.column_name]=i.column_data
                    sections['column_data']=i.column_data
                    sections['table_ref_id']=i.table_ref_id
                    sections['table_id']=i.table_id
                    sections['id']=i.table_data_id
                    sections['table_data_id']=i.table_data_id
                    sections['tab_rel_id']=i.tab_rel_id
                    sections['user_id']=i.user_id
            # print("91 sections", sections)
            if sections != "":
                items.append(sections)   
                sections = {}
                # refId=[] 

        return items      
    except Exception as error:
        return []
    
def DynamicColumnData(data):
    try:
        ColumnKey = []
        for key, value in data.items():
            if key=='table_id' or key =='table_ref_id' or key == 'id' or key =='tab_rel_id':
                pass
            elif key=='Status':
                ColumnKey.append({
                    'key': key,
                    'name': key,
                })
            else:
                ColumnKey.append({
                    'key': key,
                    'name': key,
                })
        ColumnKey.append({
            'key': 'Action',
            'name': 'Action',
        })        
        return ColumnKey
    
    except Exception as err:
        return []
    
def DatabaseSetUpFunction(userId):
    try:
        # print("122 userId", userId, type(userId))
        db=1
        db_set_up_data = Table_data_info.objects.filter(table_id=620, user_id=userId)
        # print("126 db_set_up_data", db_set_up_data)
        main_data = DynamicTableData(db_set_up_data)
        # print("126 main_data", main_data)
        for item in main_data:
            if item['ConfKey'].lower() == "db":
                db=int(item['ConfValue'])
        # print("130 db", db)        
        return db
    except Exception as error:
        print("133 error", error)
        return 1

def DuplicateValueFunctionRemove(key, userId):
    try:
        db_set_up_data = Table_data_info.objects.filter(table_id=620, table_col_id=2, user_id=userId)
        main_data = DynamicTableData(db_set_up_data)
        # print("134 main_data", main_data)
        for item in main_data:
            if item['ConfKey'].lower() == key.lower():
                record = Table_data_info.objects.filter(table_id=620, table_ref_id=item['table_ref_id'], user_id=userId)
                if record:
                    for i in record:
                        table_data = Table_data_info.objects.get(table_data_id=i.table_data_id)
                        table_data.delete()
                return True 
        return False                       
    except Exception as error:
        return False
    
def DynamicTableInsertFunction(data, user_id):
    try:
        table_data=[]
        for item in data:
            if item['user_id'] != "0":
                table_data_list = excuteCreateData(item)
                table_data.append(table_data_list)
            else:
                table_data_list = excuteCreateData(item)
                table_data.append(table_data_list)
        return table_data
    
    except Exception as error:
        return [] 


def DynamicTableDeleteByRefIdFunction(table_id, user_id, table_ref_id):
    try:
        if user_id != "0":
            paramList={
                'table_id': table_id,
                'user_id': user_id,
                'table_ref_id': table_ref_id
            }
            table_data = getFilterData(paramList)
            for td in table_data:
                paramList2={
                    'table_data_id': td.table_data_id,
                    'user_id': user_id
                }
                record = excuteGetData(paramList2)
                record.delete()
            return True, "Delete Data Successfully."
        else:
            paramList={
                'table_id': table_id,
                'table_ref_id': table_ref_id
            }
            table_data = getFilterData(paramList)
            for td in table_data:
                paramList2={
                    'table_data_id': td.table_data_id,
                }
                record = excuteGetData(paramList2)
                record.delete()
            return True, "Delete Data Successfully."

    except Exception as error:
        return False, "Something Problem, Can't Delete Data Problem."  
       


  
def ExistColumnDeleteRefIdBaseData(table_id, table_col_id, column_data, user_id):
    try:
        paramList={
            'table_id': table_id,
            'table_col_id': table_col_id,
            'user_id': user_id
        }
        table_col_data_exist = getFilterData(paramList) 
        if len(table_col_data_exist)!=0:
            for tcd in table_col_data_exist:
                if tcd.column_data == column_data:
                    result, message = DynamicTableDeleteByRefIdFunction(tcd.table_id, tcd.user_id, tcd.table_ref_id)
                    return result, message
        else:
            False, "Table Col Id Data Not Found"        
    except Exception as error:
        return False, error
    
def ExistColumnCheck(table_id, table_col_id, column_data, user_id, db):
    try:
        paramList={
            'table_id': table_id,
            'table_col_id': table_col_id,
            'user_id': user_id
        }
        table_col_data_exist = getFilterData(paramList)    
        if len(table_col_data_exist)!=0:
            count=0
            for tcd in table_col_data_exist:
                if tcd.column_data == column_data:
                    count+=1
            if count > 0:        
                return True, f"{tcd.column_name} {column_data} is already exists. Please try again another {tcd.column_name}"
            else:
                return False, f"Data is not found" 
        else:
            return False, f"Data is not found"        
    except Exception as error:
        return False, error

def CreateData1(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_data_info.objects.create(**filters)

def CreateData2(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_data_info2.objects.create(**filters)

def CreateData3(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_data_info3.objects.create(**filters)

def excuteCreateData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallCreateData = globals()[f"CreateData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # # return call_func(functionCallCreateData, **paramList)           
    # return functionCallCreateData(*paramList.values())
    return functionCallCreateData(paramList)
    # Get the original function inside multipledispatch
    # original_func = functionCallCreateData.dispatch(*[type(v) for v in paramList.values()])
    # sig = inspect.signature(original_func)
    # args = [paramList[name] for name in sig.parameters.keys()]
    # return original_func(*args)


def UpdateData1(paramList, updateList):
    try:
        filters = {}
        if paramList['table_data_id'] is not None:
            filters['table_data_id'] = paramList['table_data_id']
        if paramList['table_id'] is not None:
            filters['table_id'] = paramList['table_id'] 
        if paramList['table_col_id'] is not None:
            filters['table_col_id'] = paramList['table_col_id']
        if paramList['column_name'] is not None:
            filters['column_name'] = paramList['column_name']
        if paramList['column_data'] is not None:
            filters['column_data'] = paramList['column_data']
        if paramList['col_data_type'] is not None:
            filters['col_data_type'] = paramList['col_data_type']
        if paramList['table_ref_id'] is not None:
            filters['table_ref_id'] = paramList['table_ref_id']
        if paramList['tab_rel_id'] is not None:
            filters['tab_rel_id'] = paramList['tab_rel_id']
        if paramList['user_id'] is not None:
            filters['user_id'] = paramList['user_id']
        record = Table_data_info.objects.get(**filters)
        record.column_data=updateList['column_data']
        record.save()
        return True
    except:
        return False


def UpdateData2(paramList, updateList):
    try:
        filters = {}
        if paramList['table_data_id'] is not None:
            filters['table_data_id'] = paramList['table_data_id']
        if paramList['table_id'] is not None:
            filters['table_id'] = paramList['table_id'] 
        if paramList['table_col_id'] is not None:
            filters['table_col_id'] = paramList['table_col_id']
        if paramList['column_name'] is not None:
            filters['column_name'] = paramList['column_name']
        if paramList['column_data'] is not None:
            filters['column_data'] = paramList['column_data']
        if paramList['col_data_type'] is not None:
            filters['col_data_type'] = paramList['col_data_type']
        if paramList['table_ref_id'] is not None:
            filters['table_ref_id'] = paramList['table_ref_id']
        if paramList['tab_rel_id'] is not None:
            filters['tab_rel_id'] = paramList['tab_rel_id']
        if paramList['user_id'] is not None:
            filters['user_id'] = paramList['user_id']
        record = Table_data_info2.objects.get(**filters)
        record.column_data=updateList['column_data']
        record.save()
        return True
    except:
        return False


def excuteUpdateData(paramList, updateList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallUpdateData = globals()[f"UpdateData{db}"]      
    return functionCallUpdateData(paramList, updateList)  
  
def GetData1(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    print("267 **filters", filters)
    return Table_data_info.objects.get(**filters)
   


def GetData2(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    print("342 **filters", filters)
    return Table_data_info2.objects.get(**filters)


def excuteGetData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallGetData = globals()[f"GetData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallGetData, **paramList)
    # return functionCallGetData(*paramList.values()) 
    return functionCallGetData(paramList)
    # original_func = functionCallGetData.dispatch(*[type(v) for v in paramList.values()])
    # sig = inspect.signature(original_func)
    # args = [paramList[name] for name in sig.parameters.keys()]
    # return original_func(*args)    


def FilterData1(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    data = Table_data_info.objects.filter(**filters)
    return data
    # return Table_data_info.objects.filter(**filters)
    # return Table_data_info.objects.filter(**filters).order_by('-table_ref_id')


def FilterData2(paramList):
    print("FilterData2")
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    data = Table_data_info2.objects.filter(**filters)
    print("499 data", data)
    return data
    # return Table_data_info2.objects.filter(**filters)

def getFilterData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallFilterData = globals()[f"FilterData{db}"]      
    return functionCallFilterData(paramList)


def CountFilterData1(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_data_info.objects.filter(**filters).count()


def CountFilterData2(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_data_info2.objects.filter(**filters).count()

def getCountFilterData(paramList):
    print("372 paramList", paramList)
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1
   
    functionCallCountFilterData = globals()[f"CountFilterData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    # formatted = ", ".join(f'{k}={repr(v)}' for k, v in paramList.items())
    # return call_func(functionCallCountFilterData, formatted) 
    # return functionCallCountFilterData(*paramList.values()) 
    return functionCallCountFilterData(paramList)
     

def ExistCheckFilterData1(paramList):
    try:
        filters = {}
        if paramList['table_data_id'] is not None:
            filters['table_data_id'] = paramList['table_data_id']
        if paramList['table_id'] is not None:
            filters['table_id'] = paramList['table_id'] 
        if paramList['table_col_id'] is not None:
            filters['table_col_id'] = paramList['table_col_id']
        if paramList['column_name'] is not None:
            filters['column_name'] = paramList['column_name']
        if paramList['column_data'] is not None:
            filters['column_data'] = paramList['column_data']
        if paramList['col_data_type'] is not None:
            filters['col_data_type'] = paramList['col_data_type']
        if paramList['table_ref_id'] is not None:
            filters['table_ref_id'] = paramList['table_ref_id']
        if paramList['tab_rel_id'] is not None:
            filters['tab_rel_id'] = paramList['tab_rel_id']
        if paramList['user_id'] is not None:
            filters['user_id'] = paramList['user_id']
        if Table_data_info.objects.filter(**filters).exists():
            return True
        else:
            return False
    except:
        return False


def ExistCheckFilterData2(paramList):
    try:
        filters = {}
        if paramList['table_data_id'] is not None:
            filters['table_data_id'] = paramList['table_data_id']
        if paramList['table_id'] is not None:
            filters['table_id'] = paramList['table_id'] 
        if paramList['table_col_id'] is not None:
            filters['table_col_id'] = paramList['table_col_id']
        if paramList['column_name'] is not None:
            filters['column_name'] = paramList['column_name']
        if paramList['column_data'] is not None:
            filters['column_data'] = paramList['column_data']
        if paramList['col_data_type'] is not None:
            filters['col_data_type'] = paramList['col_data_type']
        if paramList['table_ref_id'] is not None:
            filters['table_ref_id'] = paramList['table_ref_id']
        if paramList['tab_rel_id'] is not None:
            filters['tab_rel_id'] = paramList['tab_rel_id']
        if paramList['user_id'] is not None:
            filters['user_id'] = paramList['user_id']
        if Table_data_info2.objects.filter(**filters).exists():
            return True
        else:
            return False
    except:
        return False


def getExistCheckFilterData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallExistCheckFilterData = globals()[f"ExistCheckFilterData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallExistCheckFilterData, **paramList)   
    # return functionCallExistCheckFilterData(*paramList.values())
    return functionCallExistCheckFilterData(paramList)


def FirstCheckFilterData1(paramList):
    try:
        filters = {}
        if paramList['table_data_id'] is not None:
            filters['table_data_id'] = paramList['table_data_id']
        if paramList['table_id'] is not None:
            filters['table_id'] = paramList['table_id'] 
        if paramList['table_col_id'] is not None:
            filters['table_col_id'] = paramList['table_col_id']
        if paramList['column_name'] is not None:
            filters['column_name'] = paramList['column_name']
        if paramList['column_data'] is not None:
            filters['column_data'] = paramList['column_data']
        if paramList['col_data_type'] is not None:
            filters['col_data_type'] = paramList['col_data_type']
        if paramList['table_ref_id'] is not None:
            filters['table_ref_id'] = paramList['table_ref_id']
        if paramList['tab_rel_id'] is not None:
            filters['tab_rel_id'] = paramList['tab_rel_id']
        if paramList['user_id'] is not None:
            filters['user_id'] = paramList['user_id']
        if not Table_data_info.objects.filter(**filters).first():
            return True
        else:
            return False
    except:
        return False           
      
def FirstCheckFilterData2(paramList):
    try:
        filters = {}
        if paramList['table_data_id'] is not None:
            filters['table_data_id'] = paramList['table_data_id']
        if paramList['table_id'] is not None:
            filters['table_id'] = paramList['table_id'] 
        if paramList['table_col_id'] is not None:
            filters['table_col_id'] = paramList['table_col_id']
        if paramList['column_name'] is not None:
            filters['column_name'] = paramList['column_name']
        if paramList['column_data'] is not None:
            filters['column_data'] = paramList['column_data']
        if paramList['col_data_type'] is not None:
            filters['col_data_type'] = paramList['col_data_type']
        if paramList['table_ref_id'] is not None:
            filters['table_ref_id'] = paramList['table_ref_id']
        if paramList['tab_rel_id'] is not None:
            filters['tab_rel_id'] = paramList['tab_rel_id']
        if paramList['user_id'] is not None:
            filters['user_id'] = paramList['user_id']
        if not Table_data_info2.objects.filter(**filters).first():
            return True
        else:
            return False
    except:
        return False           


def getFirstCheckFilterData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallFirstCheckFilterData = globals()[f"FirstCheckFilterData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallFirstCheckFilterData, **paramList)      
    return functionCallFirstCheckFilterData(paramList)

###########  Table Info Dtl Start ################

def FilterDataTableInfoDtl1(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_name'] is not None:
        filters['table_name'] = paramList['table_name']
    if paramList['table_description'] is not None:
        filters['table_description'] = paramList['table_description']
    if paramList['table_type'] is not None:
        filters['table_type'] = paramList['table_type']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_info_dtl.objects.filter(**filters)

def FilterDataTableInfoDtl2(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_name'] is not None:
        filters['table_name'] = paramList['table_name']
    if paramList['table_description'] is not None:
        filters['table_description'] = paramList['table_description']
    if paramList['table_type'] is not None:
        filters['table_type'] = paramList['table_type']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_info_dtl2.objects.filter(**filters)

def getFilterDataTableInfoDtl(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except Exception as error:
        db = 1
    functionCallFilterDataTableInfoDtl = globals()[f"FilterDataTableInfoDtl{db}"]      
    return functionCallFilterDataTableInfoDtl(paramList)


def CreateDataTableInfoDtl1(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_name'] is not None:
        filters['table_name'] = paramList['table_name']
    if paramList['table_description'] is not None:
        filters['table_description'] = paramList['table_description']
    if paramList['table_type'] is not None:
        filters['table_type'] = paramList['table_type']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_info_dtl.objects.create(**filters)

def CreateDataTableInfoDtl2(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_name'] is not None:
        filters['table_name'] = paramList['table_name']
    if paramList['table_description'] is not None:
        filters['table_description'] = paramList['table_description']
    if paramList['table_type'] is not None:
        filters['table_type'] = paramList['table_type']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_info_dtl2.objects.create(**filters)

def excuteCreateDataTableInfoDtl(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except Exception as error:
        db = 1
    functionCallCreateDataTableInfoDtl = globals()[f"CreateDataTableInfoDtl{db}"]      
    return functionCallCreateDataTableInfoDtl(paramList)


def AllDataTableInfoDtl1(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_name'] is not None:
        filters['table_name'] = paramList['table_name']
    if paramList['table_description'] is not None:
        filters['table_description'] = paramList['table_description']
    if paramList['table_type'] is not None:
        filters['table_type'] = paramList['table_type']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_info_dtl.objects.all().order_by('-table_id')

def AllDataTableInfoDtl2(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_name'] is not None:
        filters['table_name'] = paramList['table_name']
    if paramList['table_description'] is not None:
        filters['table_description'] = paramList['table_description']
    if paramList['table_type'] is not None:
        filters['table_type'] = paramList['table_type']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_info_dtl2.objects.all().order_by('-table_id')

def excuteAllDataTableInfoDtl(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except Exception as error:
        db = 1
    functionCallAllDataTableInfoDtl = globals()[f"AllDataTableInfoDtl{db}"]      
    return functionCallAllDataTableInfoDtl(paramList)


###########  Table Info Dtl End ################


###########  Table Col Info Start ################

def FilterDataTableColInfo1(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['col_desc'] is not None:
        filters['col_desc'] = paramList['col_desc']
    if paramList['col_classi'] is not None:
        filters['col_classi'] = paramList['col_classi']
    if paramList['col_visible'] is not None:
        filters['col_visible'] = paramList['col_visible']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_col_info.objects.filter(**filters).order_by('-table_id')

def FilterDataTableColInfo2(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['col_desc'] is not None:
        filters['col_desc'] = paramList['col_desc']
    if paramList['col_classi'] is not None:
        filters['col_classi'] = paramList['col_classi']
    if paramList['col_visible'] is not None:
        filters['col_visible'] = paramList['col_visible']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_col_info2.objects.filter(**filters).order_by('-table_id')


def getFilterDataTableColInfo(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallFilterDataTableColInfo = globals()[f"FilterDataTableColInfo{db}"]      
    return functionCallFilterDataTableColInfo(paramList) 


def CreateDataTableColInfo1(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['col_desc'] is not None:
        filters['col_desc'] = paramList['col_desc']
    if paramList['col_classi'] is not None:
        filters['col_classi'] = paramList['col_classi']
    if paramList['col_visible'] is not None:
        filters['col_visible'] = paramList['col_visible']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_col_info.objects.create(**filters)

def CreateDataTableColInfo2(paramList):
    filters = {}
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['col_desc'] is not None:
        filters['col_desc'] = paramList['col_desc']
    if paramList['col_classi'] is not None:
        filters['col_classi'] = paramList['col_classi']
    if paramList['col_visible'] is not None:
        filters['col_visible'] = paramList['col_visible']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']
    return Table_col_info2.objects.create(**filters)


def excuteCreateDataTableColInfo(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallCreateDataTableColInfo = globals()[f"CreateDataTableColInfo{db}"]      
    return functionCallCreateDataTableColInfo(paramList)     



###########  Table Col Info End ################


def DeleteData1(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']

    if paramList['table_id'] == 620:
        record = Table_data_info.objects.filter(**filters)
        if record:
            for i in record:
                table_data = Table_data_info.objects.get(table_data_id=i.table_data_id, user_id=i.user_id)
                table_data.delete() 

    if paramList['user_id'] == "0":
        APICALLFUNCTION('DeleteTableRowWithTableRefId mutation', 'null')
        record = Table_data_info.objects.filter(table_id=paramList['table_id'], table_ref_id=paramList['table_ref_id'])
        if record:
            for i in record:
                table_data = Table_data_info.objects.get(table_data_id=i.table_data_id)
                table_data.delete()
            return True
        else:
            return False
                
    else:
        APICALLFUNCTION('DeleteTableRowWithTableRefId mutation', 'null')
        record = Table_data_info.objects.filter(**filters)
        if record:
            for i in record:
                table_data = Table_data_info.objects.get(table_data_id=i.table_data_id, user_id=i.user_id)
                table_data.delete()
            return True
        else:
            return False


def DeleteData2(paramList):
    filters = {}
    if paramList['table_data_id'] is not None:
        filters['table_data_id'] = paramList['table_data_id']
    if paramList['table_id'] is not None:
        filters['table_id'] = paramList['table_id'] 
    if paramList['table_col_id'] is not None:
        filters['table_col_id'] = paramList['table_col_id']
    if paramList['column_name'] is not None:
        filters['column_name'] = paramList['column_name']
    if paramList['column_data'] is not None:
        filters['column_data'] = paramList['column_data']
    if paramList['col_data_type'] is not None:
        filters['col_data_type'] = paramList['col_data_type']
    if paramList['table_ref_id'] is not None:
        filters['table_ref_id'] = paramList['table_ref_id']
    if paramList['tab_rel_id'] is not None:
        filters['tab_rel_id'] = paramList['tab_rel_id']
    if paramList['user_id'] is not None:
        filters['user_id'] = paramList['user_id']

    if paramList['table_id'] == 620:
        record = Table_data_info2.objects.filter(**filters)
        if record:
            for i in record:
                table_data = Table_data_info2.objects.get(table_data_id=i.table_data_id, user_id=i.user_id)
                table_data.delete() 

    if paramList['user_id'] == "0":
        APICALLFUNCTION('DeleteTableRowWithTableRefId mutation', 'null')
        record = Table_data_info2.objects.filter(table_id=paramList['table_id'], table_ref_id=paramList['table_ref_id'])
        if record:
            for i in record:
                table_data = Table_data_info2.objects.get(table_data_id=i.table_data_id)
                table_data.delete()
            return True
        else:
            return False
                
    else:
        APICALLFUNCTION('DeleteTableRowWithTableRefId mutation', 'null')
        record = Table_data_info2.objects.filter(**filters)
        if record:
            for i in record:
                table_data = Table_data_info2.objects.get(table_data_id=i.table_data_id, user_id=i.user_id)
                table_data.delete()
            return True
        else:
            return False



def excuteDeleteData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_db'])
    except:
        db = 1

    functionCallDeleteData = globals()[f"DeleteData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallDeleteData, **paramList) 
    return functionCallDeleteData(paramList)


###########  Json Data Releted Function Start ################
def GetJsonDataUserTableData(user_db, user_id, table_id):
    fileName = main_media_url+f'/media/upload_file/user_data/user_table_data{user_db}.json'
    user_table_data_col=[]
    if user_id !="" and table_id !="":
        if os.path.isfile(fileName):
            f = open(fileName)
            data = json.load(f)
            user_table_data_col = data[user_id][table_id]     
            return True, user_table_data_col 
    else:
        return False, user_table_data_col


def GetJsonDataTableInfoDetail(user_db, user_id):
    fileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl{user_db}.json'
    table_data=[]
    if os.path.isfile(fileName):
        f = open(fileName)
        data = json.load(f)
        table_info_dtl = data[f'table_info_dtl{user_db}']
        table_data = [x for x in table_info_dtl if x['user_id'] == user_id]  
    return table_data  

def GetJsonDataTableColInfo(user_db, user_id):
    try:
        tableItem = []
        tableSections = {}
        columnItem = []
        columnSections = {}

        TableInfoDtlfileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl{user_db}.json'
        TableColInfofileName = main_media_url+f'/media/upload_file/user_data/table_col_info{user_db}.json'

        if os.path.isfile(TableInfoDtlfileName) and os.path.isfile(TableColInfofileName):
            f = open(TableInfoDtlfileName)
            json_data = json.load(f)
            table_info_dtl_data = json_data[f'table_info_dtl{user_db}']  

            f1 = open(TableColInfofileName)
            json_data1 = json.load(f1)
            table_col_info_data = json_data1[f'table_col_info{user_db}']    

            for tid in table_info_dtl_data:
                if tid['user_id'] == user_id:
                    tableSections['table']=tid['table_name']
                    tableSections['id']=tid['table_id']
                    tableSections['type']=tid['table_type']

                    table_col_info_data_filter = [x for x in table_col_info_data if x['table_id'] == tid['table_id'] and tid['user_id'] == user_id]
                    for cdf in table_col_info_data_filter:
                        columnSections['no']=cdf['table_col_id']
                        columnSections['name']=cdf['column_name']
                        if len(columnSections)!=0:
                            columnItem.append(columnSections)
                            columnSections={}
                    tableSections['column']=columnItem       
                    if len(tableSections)!=0:
                        tableItem.append(tableSections)
                        tableSections={}
                        columnItem=[]
            return True, tableItem 
        return True, tableItem    
    except:
        return False, []

def CreateJsonDataTableColInfo(user_db, data):
    try:
        fileName = main_media_url+f'/media/upload_file/user_data/table_col_info{user_db}.json'
        TableInfoDtlfileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl{user_db}.json'
        # ChangeLogFunction(folder_path=f'/media/upload_file/user_data/table_col_info{user_db}.json', api_url=main_url+f'/media/upload_file/user_data/table_col_info{user_db}.json')
        # ChangeLogFunction(folder_path=f'/media/upload_file/user_data/table_info_dtl{user_db}.json', api_url=main_url+f'/media/upload_file/user_data/table_info_dtl{user_db}.json')

        if os.path.isfile(fileName) and os.path.isfile(TableInfoDtlfileName):
            f = open(TableInfoDtlfileName)
            json_data = json.load(f)
            table_info_dtl_data = json_data[f'table_info_dtl{user_db}']
                
            table_data_filter = [x for x in table_info_dtl_data if x['table_name'] == data['table_name'] and x['user_id'] == data['user_id']]
            for key, value in data['items'].items():
                f1= open(fileName)
                json_data1 = json.load(f1)
                table_col_info_data1 = json_data1[f'table_col_info{user_db}']
                result_col_type = value.split(",")
                if any(
                    x['table_id'] == table_data_filter[0]['table_id']
                    and x['table_col_id'] == key
                    and x['column_name'] == result_col_type[0]
                    and x['user_id'] == data['user_id']
                    for x in table_col_info_data1
                ):
                    return False, 'Table column name already exists.'
                new_data = {
                    "id": len(table_col_info_data1)+1,
                    "table_id": table_data_filter[0]['table_id'],
                    "table_col_id": key,
                    "column_name": result_col_type[0],
                    "col_desc": result_col_type[0],
                    "col_data_type": result_col_type[1],
                    "col_classi": "internal",
                    "col_visible": "True",
                    "user_id": data['user_id'],
                }
                write_json(new_data, fileName, f"table_col_info{user_db}")
            return True, "Json Table Column Created Successfully."
        return False, "Something Wrong!"    
    except:
        return False, "Something Wrong!" 

###########  Json Data Releted Function End ################


def JsonTableDataFetchFunction(userId):
    try:
        db = 1
        try:
            db = DatabaseSetUpFunction(userId)
        except:
            db = 1
        result, data = GetJsonDataTableColInfo(db, userId)
        if result == True:
            return data
        else:
            return data
       
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  


def ReferenceJsonTableDataFetchFunction(userId):
    try:
        db = DatabaseSetUpFunction(userId)
        fileName = main_media_url+'/media/upload_file/yahoo_finance_hist'
        dir_list = os.listdir(fileName)
        # print("181 dir_list", dir_list)
        tableItem = []
        tableSections = {}
        columnItem = []
        columnSections = {}

        for m in dir_list:
            # print("183 m", m)
            tableSections['table']=m
            tableSections['type']='reference_json_data'
            fileNameMain = main_media_url+'/media/upload_file/yahoo_finance_hist/'+m
            # print("185 fileNameMain", fileNameMain)
            if os.path.isfile(fileNameMain):
                f = open(fileNameMain)
                json_data = json.load(f)
                reference_json_data = json_data['data']  
                # print("189 reference_json_data", reference_json_data[0])
                count=0
                if len(reference_json_data) !=0:
                    for key, value in reference_json_data[0].items():
                        count+=1
                        # print(f"Key: {key}, Value: {value}, count: {count}")
                        columnSections['no']=count
                        columnSections['name']=key
                        if len(columnSections)!=0:
                            columnItem.append(columnSections)
                            columnSections={}

                    tableSections['column']=columnItem       
                    if len(tableSections)!=0:
                        tableItem.append(tableSections)
                        tableSections={}
                        columnItem=[]  
        # print("213 tableItem", tableItem)            
        return tableItem                 
         
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  


def TableDataFetchFunction(userId):
    try:
        tableItem = []
        tableSections = {}
        columnItem = []
        columnSections = {}
        print("998 userId", userId)
        table_info = getFilterDataTableInfoDtl({
            'table_id': None,
            'table_name': None,
            'table_description': None,
            'table_type': None,
            'user_id': userId,
            'user_db': userId
        })
        for t in table_info:
            tableSections['table']=t.table_name
            tableSections['id']=t.table_id
            tableSections['type']=t.table_type
            print("322")
            table_col_info = getFilterDataTableColInfo({
                'table_id': t.table_id,
                'table_col_id': None,
                'column_name': None,
                'col_data_type': None,
                'col_desc': None,
                'col_classi': None,
                'col_visible': None,
                'user_id': userId,
                'user_db': userId
            })
            print("333 table_col_info", table_col_info)
            for c in table_col_info:
                columnSections['no']=c.table_col_id
                columnSections['name']=c.column_name
                if len(columnSections)!=0:
                    columnItem.append(columnSections)
                    columnSections={}
            tableSections['column']=columnItem       
            if len(tableSections)!=0:
                tableItem.append(tableSections)
                tableSections={}
                columnItem=[]
        # print("tableItem", tableItem)
        return tableItem 
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  

def FlowChartDataFetchFunction(userId):
    try:
        table_data = getFilterData({
            'table_data_id': None,
            'table_id': 471,
            'table_col_id': None,
            'column_name': None,
            'column_data': None,
            'col_data_type': None,
            'table_ref_id': None,
            'tab_rel_id': None,
            'user_id': userId,
            'user_db': userId
        })
        tableItem=DynamicTableData(table_data)
        return tableItem 
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  
     

def AllTableDataFetchFunction(userId):
    try:
        tableItem = []
        tableSections = {}
        columnItem = []
        columnSections = {}
        table_info = getFilterDataTableInfoDtl({
            'table_id': None,
            'table_name': None,
            'table_description': None,
            'table_type': None,
            'user_id': userId,
            'user_db': userId
        }) 
        for t in table_info:
            tableSections['table']=t.table_name
            tableSections['id']=t.table_id
            tableSections['type']=t.table_type
            table_col_info = getFilterDataTableColInfo({
                'table_id': t.table_id,
                'table_col_id': None,
                'column_name': None,
                'col_data_type': None,
                'col_desc': None,
                'col_classi': None,
                'col_visible': None,
                'user_id': userId,
                'user_db': userId
            })
            for c in table_col_info:
                columnSections['no']=c.table_col_id
                columnSections['name']=c.column_name
                if len(columnSections)!=0:
                    columnItem.append(columnSections)
                    columnSections={}
            tableSections['column']=columnItem       
            if len(tableSections)!=0:
                tableItem.append(tableSections)
                tableSections={}
                columnItem=[]

        db = 1
        try:
            db = DatabaseSetUpFunction(userId)
        except:
            db = 1

        TableInfoDtlfileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl{db}.json'
        TableColInfofileName = main_media_url+f'/media/upload_file/user_data/table_col_info{db}.json'

        if os.path.isfile(TableInfoDtlfileName) and os.path.isfile(TableColInfofileName):
            f = open(TableInfoDtlfileName)
            json_data = json.load(f)
            table_info_dtl_data = json_data[f'table_info_dtl{db}']  

            f1 = open(TableColInfofileName)
            json_data1 = json.load(f1)
            table_col_info_data = json_data1[f'table_col_info{db}']    

            for tid in table_info_dtl_data:
                if tid['user_id'] == userId:
                    tableSections['table']=tid['table_name']
                    tableSections['id']=tid['table_id']
                    tableSections['type']=tid['table_type']

                    table_col_info_data_filter = [x for x in table_col_info_data if x['table_id'] == tid['table_id'] and tid['user_id'] == userId]
                    for cdf in table_col_info_data_filter:
                        columnSections['no']=cdf['table_col_id']
                        columnSections['name']=cdf['column_name']
                        if len(columnSections)!=0:
                            columnItem.append(columnSections)
                            columnSections={}
                    tableSections['column']=columnItem       
                    if len(tableSections)!=0:
                        tableItem.append(tableSections)
                        tableSections={}
                        columnItem=[]
        return tableItem

    except Exception as error:
        return []
        # return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  

def GetTableDataRelIdInfoByUserFunction(userId, tableId, tableColId, tabRelId):
    try:
        user_id=userId
        table_id= tableId
        table_col_id=tableColId
        tab_rel_id=tabRelId
        # print("1159 user_id", user_id)
        if user_id != "":
            startTime = CurrentTimeFunc()
            APICALLFUNCTION('get_table_data_rel_id_info', 'null')
            if table_col_id==0 and tab_rel_id=="":
                data_t = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': user_id,
                    'user_db': user_id
                })
                data = DynamicTableData(data_t)
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))	
                return data
            elif tab_rel_id=="":
                data_t = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': table_col_id,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': user_id,
                    'user_db': user_id
                })
                data = DynamicTableData(data_t)
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))
                return data
            elif table_col_id==0:
                data_t = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': tab_rel_id,
                    'user_id': user_id,
                    'user_db': user_id
                }) 
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))
                return data

                    
            data_t = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': table_col_id,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': tab_rel_id,
                    'user_id': user_id,
                    'user_db': user_id
                }) 
            endTime = CurrentTimeFunc()
            loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
            value_count = ValueCountFunc(data)
            DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))    
            return data

        return []    
        # else:
        #     startTime = CurrentTimeFunc()
        #     APICALLFUNCTION('get_table_data_rel_id_info', 'null')
        #     if table_col_id==0 and tab_rel_id=="":
        #         data_t =  getFilterData({
        #             'table_data_id': None,
        #             'table_id': table_id,
        #             'table_col_id': None,
        #             'column_name': None,
        #             'column_data': None,
        #             'col_data_type': None,
        #             'table_ref_id': None,
        #             'tab_rel_id': None,
        #             'user_id': None,
        #             'user_db': None
        #         })
        #         data = DynamicTableData(data_t)
        #         endTime = CurrentTimeFunc()
        #         loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
        #         value_count = ValueCountFunc(data)
        #         DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))	
        #         return data
        #     elif tab_rel_id=="":
        #         data_t = getFilterData({
        #             'table_data_id': None,
        #             'table_id': table_id,
        #             'table_col_id': table_col_id,
        #             'column_name': None,
        #             'column_data': None,
        #             'col_data_type': None,
        #             'table_ref_id': None,
        #             'tab_rel_id': None,
        #             'user_id': None,
        #             'user_db': None
        #         })
        #         data = DynamicTableData(data_t)
        #         endTime = CurrentTimeFunc()
        #         loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
        #         value_count = ValueCountFunc(data)
        #         DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))
        #         return data
        #     elif table_col_id==0:
        #         data_t = data_t = getFilterData({
        #             'table_data_id': None,
        #             'table_id': table_id,
        #             'table_col_id': None,
        #             'column_name': None,
        #             'column_data': None,
        #             'col_data_type': None,
        #             'table_ref_id': None,
        #             'tab_rel_id': tab_rel_id,
        #             'user_id': None,
        #             'user_db': None
        #         })
        #         data = DynamicTableData(data_t)
        #         endTime = CurrentTimeFunc()
        #         loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
        #         value_count = ValueCountFunc(data)
        #         DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))
        #         return data
          
        #     data_t = getFilterData({
        #             'table_data_id': None,
        #             'table_id': table_id,
        #             'table_col_id': table_col_id,
        #             'column_name': None,
        #             'column_data': None,
        #             'col_data_type': None,
        #             'table_ref_id': None,
        #             'tab_rel_id': tab_rel_id,
        #             'user_id': None,
        #             'user_db': None
        #         })
        #     data = DynamicTableData(data_t)
        #     endTime = CurrentTimeFunc()
        #     loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
        #     value_count = ValueCountFunc(data)
        #     DataFetch_Static("get_table_data_rel_id_info", "model data", value_count, round(loadTime, 6))    
        #     return data

    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  


def TableDataColumnUpdateFunction(user_id, table_id, table_ref_id, column_name, column_data):
    try:
        if user_id != "0": 
            return excuteUpdateData(
                {
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': column_name,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': table_ref_id,
                    'tab_rel_id': None,
                    'user_id': user_id,
                    'user_db': user_id
                },{
                    'column_data': column_data
                }
            )
            # return True
        else:
            return excuteUpdateData(
                {
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': column_name,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': table_ref_id,
                    'tab_rel_id': None,
                    'user_id': None,
                    'user_db': None
                },{
                    'column_data': column_data
                }
            )

    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  


def DynamicTableCreateFunction(data):
    try:
        db = DatabaseSetUpFunction(data['user_id'])
       
        if data['table_id'] == 39:
            if data['mode'].lower() == 'create':
                result, message = ExistColumnCheck(39, 3, data['data'][2]['column_data'], data['user_id'], db)
                result1, message1 = ExistColumnCheck(39, 4, data['data'][3]['column_data'], data['user_id'], db)
                if result == True:
                    return [], False, message 
                if result1 == True:
                    return [], False, message1 
                    
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(39, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 
                
        if data['table_id'] == 40:
            if data['mode'].lower() == 'create':
                # result, message = ExistColumnCheck(39, 3, data['data'][2]['column_data'], data['user_id'])
                # result1, message1 = ExistColumnCheck(39, 4, data['data'][3]['column_data'], data['user_id'])
                # if result == True:
                #     return [], False, message 
                # if result1 == True:
                #     return [], False, message1 
                    
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(40, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 
                
        if data['table_id'] == 41:
            if data['mode'].lower() == 'create':
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(41, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 
            
        if data['table_id'] == 42:
            if data['mode'].lower() == 'create':
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(42, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 
            
        if data['table_id'] == 43:
            if data['mode'].lower() == 'create':
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(43, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 
                
        if data['table_id'] == 46:
            if data['mode'].lower() == 'create':
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(46, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 

        if data['table_id'] == 49:
            if data['mode'].lower() == 'create':
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(49, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 

        if data['table_id'] == 50:
            if data['mode'].lower() == 'create':
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Created Successfully." 
                   
            if data['mode'].lower() == 'update':
                result, message = DynamicTableDeleteByRefIdFunction(50, data['user_id'], data['table_ref_id'])
                if result == False:
                    return [], False, message 
                 
                table_data = DynamicTableInsertFunction(data['data'], data['user_id'])
                d_data = DynamicTableData(table_data)
                return d_data, True, "Table Data Updated Successfully." 
                   

    except Exception as error:
        return [], False, f"Something errors or {error}"

def DynamicTableGetFunction(data):
    try:
        table_data = []
        if data['user_id'] != "0":
            if data['table_id'] != 0 and data['table_ref_id'] != "":
                table_data = getFilterData({
                    'table_data_id': None,
                    'table_id': data['table_id'],
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': data['table_ref_id'],
                    'tab_rel_id': None,
                    'user_id': data['user_id'],
                    'user_db': data['user_id']
                })
            else:
                table_data = getFilterData({
                    'table_data_id': None,
                    'table_id': data['table_id'],
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': data['user_id'],
                    'user_db': data['user_id']
                })
        else:
            if data['table_id'] != 0 and data['table_ref_id'] != "":
                table_data = getFilterData({
                    'table_data_id': None,
                    'table_id': data['table_id'],
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': data['table_ref_id'],
                    'tab_rel_id': None,
                    'user_id': None,
                    'user_db': None
                })
            else:
                table_data =  getFilterData({
                    'table_data_id': None,
                    'table_id': data['table_id'],
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': None,
                    'user_db': None
                })

        
        d_data = DynamicTableData(table_data)
        column_name = DynamicColumnData(d_data[0])
        return d_data, column_name, True, "Dynamic Data Fetch Successfully."
    
    except Exception as error:
        return [], [], False, f"Something errors or {error}"

def DynamicTableGetByRefIdFunction(table_id, user_id, table_ref_id):
    try:
        table_data = []
        if user_id != "0":
            paramList={
                'table_id': table_id,
                'user_id': user_id,
                'table_ref_id': table_ref_id
            }
            table_data = getFilterData(paramList)
        else:
            paramList={
                'table_id': table_id,
                'table_ref_id': table_ref_id
            }
            table_data = getFilterData(paramList)

        d_data = DynamicTableData(table_data)
        return d_data
    
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  


def CouponCheckFunction(data):
    try:
        db = DatabaseSetUpFunction(data['user_id'])
        functionCall = globals()[f"FilterData{db}"]      
        def call_func(func, *args, **kwargs):
            return func(*args, **kwargs)
        
        table_data = []
        try:
            paramList={
                'table_id': table_id,
                'column_data': data['coupon_code']
            }
            data = getFilterData(paramList)
            for d in data:
                paramList={
                    'table_id': d.table_id,
                    'table_ref_id': d.table_ref_id
                }
                table_data += getFilterData(paramList)

            d_data = DynamicTableData(table_data)
            # Convert strings to datetime objects
            start_dt = datetime.strptime(d_data[0]['coupon_start_date'], "%Y-%m-%d %H:%M:%S")
            end_dt = datetime.strptime(d_data[0]['coupon_ending_date'], "%Y-%m-%d %H:%M:%S")

            # Calculate the difference
            difference = end_dt - datetime.now()  
                
            if difference.days < 0:
                return [], False, "Coupon Code time is expired." 
            return d_data, True, "Valid Coupon Code Found Successfully." 
        except:
            return [], False, "Coupon Code is not Valid. Please Valid Coupon Code." 
                       
    except Exception as error:
        return [], False, f"Something errors or {error}"


def RestaurantProductsSelesFunction(data):
    try:
        product_data = []
        sales_data = []
        if data['user_id'] !="":
            paramList={
                "table_id": data['table_id'], 
                "column_data": data['table_ref_id'], 
                "column_name": 'Restuarant_Name', 
                "user_id": data['user_id']
            }
            data = getFilterData(paramList) 
            for d in data:
                paramList2={
                    "table_id": d.table_id, 
                    "table_ref_id": d.table_ref_id, 
                    "user_id": data['user_id']
                }
                product_data += getFilterData(paramList2)

            dish_or_product_data = DynamicTableData(product_data)
            # print("1076 dish_or_product_data", dish_or_product_data)
            # print("1076 dish_or_product_data", len(dish_or_product_data))
            for dp in dish_or_product_data:
                paramList3={
                    "table_id": 45, 
                    "column_data": dp['Restuarant_Name'], 
                    "column_name": 'Restaurant_Name', 
                    "user_id": data['user_id']
                }
                s_data = getFilterData(paramList3)
                for d in s_data:
                    paramList4={
                        "table_id": 44, 
                        "column_data": d.table_ref_id, 
                        "column_name": 'Product_Rel_Id', 
                        "user_id": data['user_id']
                    }
                    order_hist_data = getFilterData(paramList4)
                    for od in order_hist_data:
                        paramList5={
                            "table_id": od.table_id, 
                            "table_ref_id": od.table_ref_id, 
                            "user_id": data['user_id']
                        }
                        sales_data += getFilterData(paramList4)


            sales_product_data = DynamicTableData(sales_data)
            # sales_column_name = DynamicColumnData(sales_product_data[0])
            # print("1088 sales_product_data", sales_product_data)
            # print("1089 sales_product_data", len(sales_product_data))
            final_data={
                'total_products': len(dish_or_product_data),
                'total_sales': len(sales_product_data),
                'products': dish_or_product_data,
                'products_column_name':  DynamicColumnData(dish_or_product_data[0]),
                'sales': sales_product_data,
                'sales_column_name': DynamicColumnData(sales_product_data[0]),
            }
                
          
            return final_data, True, "Total Products and Total Sales Data Fetch Successfully." 
        
        else:
            paramList={
                "table_id": data['table_id'], 
                "column_data": data['table_ref_id'], 
                "column_name": 'Restuarant_Name', 
            }
            data = getFilterData(paramList) 
            for d in data:
                paramList2={
                    "table_id": d.table_id, 
                    "table_ref_id": d.table_ref_id, 
                }
                product_data += getFilterData(paramList2)

            dish_or_product_data = DynamicTableData(product_data)
            for dp in dish_or_product_data:
                paramList3={
                    "table_id": 45, 
                    "column_data": dp['Restuarant_Name'], 
                    "column_name": 'Restaurant_Name', 
                }
                s_data = getFilterData(paramList3)
                for d in s_data:
                    paramList4={
                        "table_id": 44, 
                        "column_data": d.table_ref_id, 
                        "column_name": 'Product_Rel_Id', 
                    }
                    order_hist_data = getFilterData(paramList4)
                    for od in order_hist_data:
                        paramList5={
                            "table_id": od.table_id, 
                            "table_ref_id": od.table_ref_id, 
                        }
                        sales_data += getFilterData(paramList4)


            sales_product_data = DynamicTableData(sales_data)
            final_data={
                'total_products': len(dish_or_product_data),
                'total_sales': len(sales_product_data),
                'products': dish_or_product_data,
                'products_column_name':  DynamicColumnData(dish_or_product_data[0]),
                'sales': sales_product_data,
                'sales_column_name': DynamicColumnData(sales_product_data[0]),
            }
            
            return final_data, True, "Total Products and Total Sales Data Fetch Successfully." 
        
    except Exception as error:
        return [], False, f"Something errors or {error}"

    
    
def UserRoleBaseRegisterFunction(data):
    try:
        uniqueKey = generate_unique_random_number()
        paramList={
            'table_id': 47
        }
        user_count = getCountFilterData(paramList)
        paramList2={
            'table_id': 47,
            'column_name': "user_id"
        }
        user_count_number = getCountFilterData(paramList2)
        if data['create_by'].lower() == 'admin':
            if data['required']['email'] != "":
                if data['email'] != "": 
                    paramList3 = {
                        'table_id': 47,
                        'column_data': data['email']
                    }
                    result = getExistCheckFilterData(paramList3)
                    if result == True:
                        raise Exception("Email already exists. Please try again another email.")
                    else:
                        paramList4={
                            'table_id': 47,
                            'table_col_id': 1,
                            'user_id': user_count_number+1,
                            'column_data': data['email'],
                            'table_ref_id': uniqueKey,
                            'col_data_type': "String",
                            'column_name': 'email'
                        }
                        userEmail = excuteCreateData(paramList4) 
                else: 
                    raise Exception("Email is required.")
            else:
                paramList4={
                    'table_id': 47,
                    'table_col_id': 1,
                    'user_id': user_count_number+1,
                    'column_data': data['email'],
                    'table_ref_id': uniqueKey,
                    'col_data_type': "String",
                    'column_name': 'email'
                }
                userEmail = excuteCreateData(paramList4) 
                
                
            if data['required']['username'] != "":
                
                if data['username'] != "": 
                    paramList = {
                        'table_id': 47,
                        'column_data': data['username']
                    }
                    result = getExistCheckFilterData(paramList)
                    if result == True:
                        raise Exception("Username already exists. Please try again another username.")
                    else:
                        paramList={
                            'table_id': 47,
                            'table_col_id': 2,
                            'user_id': user_count_number+1,
                            'column_data': data['username'],
                            'table_ref_id': uniqueKey,
                            'col_data_type': "String",
                            'column_name': 'username'
                        }
                        username = excuteCreateData(paramList)
                else: 
                    raise Exception("Username is required.")
            else:
                paramList={
                    'table_id': 47,
                    'table_col_id': 2,
                    'user_id': user_count_number+1,
                    'column_data': data['username'],
                    'table_ref_id': uniqueKey,
                    'col_data_type': "String",
                    'column_name': 'username'
                }
                username = excuteCreateData(paramList) 

            if data['required']['phone_number'] != "":
                if data['phone_number'] != "": 
                    paramList = {
                        'table_id': 47,
                        'column_data': data['phone_number']
                    }
                    result = getExistCheckFilterData(paramList)
                    if result == True:
                        raise Exception("Phone Number already exists. Please try again another Phone Number.")
                    else:
                        paramList={
                            'table_id': 47,
                            'table_col_id': 3,
                            'user_id': user_count_number+1,
                            'column_data': data['phone_number'],
                            'table_ref_id': uniqueKey,
                            'col_data_type': "String",
                            'column_name': 'phone_number'
                        }
                        phone_number = excuteCreateData(paramList)
                else: 
                    raise Exception("Phone Number is required.")
            else:
                paramList={
                    'table_id': 47,
                    'table_col_id': 3,
                    'user_id': user_count_number+1,
                    'column_data': data['phone_number'],
                    'table_ref_id': uniqueKey,
                    'col_data_type': "String",
                    'column_name': 'phone_number'
                }
                phone_number = excuteCreateData(paramList)


            paramList={
                'table_id': 47,
                'table_col_id': 4,
                'user_id': user_count_number+1,
                'column_data': data['first_name'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'first_name'
            }
            firstName = excuteCreateData(paramList)
          
            paramList={
                'table_id': 47,
                'table_col_id': 5,
                'user_id': user_count_number+1,
                'column_data': data['last_name'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'last_name'
            }
            LastName = excuteCreateData(paramList)

            paramList={
                'table_id': 47,
                'table_col_id': 6,
                'user_id': user_count_number+1,
                'column_data': 'M',
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'middle_name'
            }
            middle_name = excuteCreateData(paramList)         
            
            paramList={
                'table_id': 47,
                'table_col_id': 7,
                'user_id': user_count_number+1,
                'column_data': data['password'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'password'
            }
            Password = excuteCreateData(paramList)

            paramList={
                'table_id': 47,
                'table_col_id': 8,
                'user_id': user_count_number+1,
                'column_data': data['user_role_type'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'user_role_type'
            }
            userRole = excuteCreateData(paramList)
        
            if data['user_role_type'].lower() == 'admin':
                paramList={
                    'table_id': 47,
                    'table_col_id': 9,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_active'
                }
                userIsActive = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 10,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_superuser'
                }
                userIsSuperuser = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 11,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_email_verified'
                }
                userEmailActivationFlag = excuteCreateData(paramList)
                
            if data['user_role_type'].lower() != 'admin':
                paramList={
                    'table_id': 47,
                    'table_col_id': 9,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_active'
                }
                userIsActive = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 10,
                    'user_id': user_count_number+1,
                    'column_data': "False",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_superuser'
                }
                userIsSuperuser = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 11,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_email_verified'
                }
                userEmailActivationFlag = excuteCreateData(paramList)
            
            
            paramList={
                'table_id': 47,
                'table_col_id': 12,
                'user_id': user_count_number+1,
                'column_data': user_count_number+1,
                'table_ref_id': uniqueKey,
                'col_data_type': "Int",
                'column_name': 'user_id'
            }
            userUserId = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 13,
                'user_id': user_count_number+1,
                'column_data': "Gender",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'gender'
            }
            gender = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 14,
                'user_id': user_count_number+1,
                'column_data': "dd-mm-yyyy",
                'table_ref_id': uniqueKey,
                'col_data_type': "datetimefield",
                'column_name': 'dob'
            }
            dob = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 15,
                'user_id': user_count_number+1,
                'column_data': "address",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'address'
            }
            address = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 16,
                'user_id': user_count_number+1,
                'column_data': "country",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'country'
            }
            country = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 17,
                'user_id': user_count_number+1,
                'column_data': "city",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'city'
            }
            city = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 18,
                'user_id': user_count_number+1,
                'column_data': "state",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'state'
            }
            state = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 19,
                'user_id': user_count_number+1,
                'column_data': "0",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'zipcode'
            }
            userZipCode = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 20,
                'user_id': user_count_number+1,
                'column_data': "/media/userProfilePicture/default.jpg",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'user_profile_picture'
            }
            userProfilePicture = excuteCreateData(paramList)
         
        
        
        else:
            if data['required']['email'] != "":
                if data['email'] != "": 
                    paramList3 = {
                        'table_id': 47,
                        'column_data': data['email']
                    }
                    result = getExistCheckFilterData(paramList3)
                    if result == True:
                        raise Exception("Email already exists. Please try again another email.")
                    else:
                        paramList4={
                            'table_id': 47,
                            'table_col_id': 1,
                            'user_id': user_count_number+1,
                            'column_data': data['email'],
                            'table_ref_id': uniqueKey,
                            'col_data_type': "String",
                            'column_name': 'email'
                        }
                        userEmail = excuteCreateData(paramList4) 
                else: 
                    raise Exception("Email is required.")
            else:
                paramList4={
                    'table_id': 47,
                    'table_col_id': 1,
                    'user_id': user_count_number+1,
                    'column_data': data['email'],
                    'table_ref_id': uniqueKey,
                    'col_data_type': "String",
                    'column_name': 'email'
                }
                userEmail = excuteCreateData(paramList4) 
                
                
            if data['required']['username'] != "":
                
                if data['username'] != "": 
                    paramList = {
                        'table_id': 47,
                        'column_data': data['username']
                    }
                    result = getExistCheckFilterData(paramList)
                    if result == True:
                        raise Exception("Username already exists. Please try again another username.")
                    else:
                        paramList={
                            'table_id': 47,
                            'table_col_id': 2,
                            'user_id': user_count_number+1,
                            'column_data': data['username'],
                            'table_ref_id': uniqueKey,
                            'col_data_type': "String",
                            'column_name': 'username'
                        }
                        username = excuteCreateData(paramList)
                else: 
                    raise Exception("Username is required.")
            else:
                paramList={
                    'table_id': 47,
                    'table_col_id': 2,
                    'user_id': user_count_number+1,
                    'column_data': data['username'],
                    'table_ref_id': uniqueKey,
                    'col_data_type': "String",
                    'column_name': 'username'
                }
                username = excuteCreateData(paramList) 

            if data['required']['phone_number'] != "":
                if data['phone_number'] != "": 
                    paramList = {
                        'table_id': 47,
                        'column_data': data['phone_number']
                    }
                    result = getExistCheckFilterData(paramList)
                    if result == True:
                        raise Exception("Phone Number already exists. Please try again another Phone Number.")
                    else:
                        paramList={
                            'table_id': 47,
                            'table_col_id': 3,
                            'user_id': user_count_number+1,
                            'column_data': data['phone_number'],
                            'table_ref_id': uniqueKey,
                            'col_data_type': "String",
                            'column_name': 'phone_number'
                        }
                        phone_number = excuteCreateData(paramList)
                else: 
                    raise Exception("Phone Number is required.")
            else:
                paramList={
                    'table_id': 47,
                    'table_col_id': 3,
                    'user_id': user_count_number+1,
                    'column_data': data['phone_number'],
                    'table_ref_id': uniqueKey,
                    'col_data_type': "String",
                    'column_name': 'phone_number'
                }
                phone_number = excuteCreateData(paramList)


            paramList={
                'table_id': 47,
                'table_col_id': 4,
                'user_id': user_count_number+1,
                'column_data': data['first_name'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'first_name'
            }
            firstName = excuteCreateData(paramList)
          
            paramList={
                'table_id': 47,
                'table_col_id': 5,
                'user_id': user_count_number+1,
                'column_data': data['last_name'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'last_name'
            }
            LastName = excuteCreateData(paramList)

            paramList={
                'table_id': 47,
                'table_col_id': 6,
                'user_id': user_count_number+1,
                'column_data': 'M',
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'middle_name'
            }
            middle_name = excuteCreateData(paramList)         
            
            paramList={
                'table_id': 47,
                'table_col_id': 7,
                'user_id': user_count_number+1,
                'column_data': data['password'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'password'
            }
            Password = excuteCreateData(paramList)

            paramList={
                'table_id': 47,
                'table_col_id': 8,
                'user_id': user_count_number+1,
                'column_data': data['user_role_type'],
                'table_ref_id': uniqueKey,
                'col_data_type': "String",
                'column_name': 'user_role_type'
            }
            userRole = excuteCreateData(paramList)
        
            if data['user_role_type'].lower() == 'admin':
                paramList={
                    'table_id': 47,
                    'table_col_id': 9,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_active'
                }
                userIsActive = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 10,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_superuser'
                }
                userIsSuperuser = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 11,
                    'user_id': user_count_number+1,
                    'column_data': "True",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_email_verified'
                }
                userEmailActivationFlag = excuteCreateData(paramList)
                
            if data['user_role_type'].lower() != 'admin':
                paramList={
                    'table_id': 47,
                    'table_col_id': 9,
                    'user_id': user_count_number+1,
                    'column_data': "False",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_active'
                }
                userIsActive = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 10,
                    'user_id': user_count_number+1,
                    'column_data': "False",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_superuser'
                }
                userIsSuperuser = excuteCreateData(paramList)
                paramList={
                    'table_id': 47,
                    'table_col_id': 11,
                    'user_id': user_count_number+1,
                    'column_data': "False",
                    'table_ref_id': uniqueKey,
                    'col_data_type': "Boolean",
                    'column_name': 'is_email_verified'
                }
                userEmailActivationFlag = excuteCreateData(paramList)
            
            
            paramList={
                'table_id': 47,
                'table_col_id': 12,
                'user_id': user_count_number+1,
                'column_data': user_count_number+1,
                'table_ref_id': uniqueKey,
                'col_data_type': "Int",
                'column_name': 'user_id'
            }
            userUserId = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 13,
                'user_id': user_count_number+1,
                'column_data': "Gender",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'gender'
            }
            gender = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 14,
                'user_id': user_count_number+1,
                'column_data': "dd-mm-yyyy",
                'table_ref_id': uniqueKey,
                'col_data_type': "datetimefield",
                'column_name': 'dob'
            }
            dob = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 15,
                'user_id': user_count_number+1,
                'column_data': "address",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'address'
            }
            address = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 16,
                'user_id': user_count_number+1,
                'column_data': "country",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'country'
            }
            country = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 17,
                'user_id': user_count_number+1,
                'column_data': "city",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'city'
            }
            city = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 18,
                'user_id': user_count_number+1,
                'column_data': "state",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'state'
            }
            state = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 19,
                'user_id': user_count_number+1,
                'column_data': "0",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'zipcode'
            }
            userZipCode = excuteCreateData(paramList)
            paramList={
                'table_id': 47,
                'table_col_id': 20,
                'user_id': user_count_number+1,
                'column_data': "/media/userProfilePicture/default.jpg",
                'table_ref_id': uniqueKey,
                'col_data_type': "string",
                'column_name': 'user_profile_picture'
            }
            userProfilePicture = excuteCreateData(paramList)

        paramList={
            'table_id': 47,
            'table_ref_id': uniqueKey,
        }
        table_data = getFilterData(paramList) 
        d_data = DynamicTableData(table_data)
        return d_data, True, "User Created Successfully."

    except Exception as error:
        return [], False, f"Something errors or {error}"


def LoginCheck(data, l_data, p_data):
    try:
        if l_data.table_ref_id==p_data.table_ref_id and l_data.user_id==p_data.user_id:
            paramList={
                'table_id': 47,
                'table_ref_id': l_data.table_ref_id,
                'user_id': l_data.user_id
            }
            flag_check = getFilterData(paramList) 

            email_active = []
            user_active = []
            for i in flag_check:
                if i.column_name=="is_email_verified" and i.column_data=="True" and i.table_ref_id==l_data.table_ref_id and i.user_id==l_data.user_id and i.table_col_id==11:
                    email_active.append(i.column_data)
                if i.column_name=="is_active" and i.column_data=="True" and i.table_ref_id==l_data.table_ref_id and i.user_id==l_data.user_id and i.table_col_id==9:
                    user_active.append(i.column_data)
                                 
            if email_active and user_active:
                if email_active[0]=="True" and user_active[0]=="True":
                    user_otp=generateOTP()
                    cts = CurrentTimeStand()
                    paramList={
                        'table_id': 48,
                        'column_data': data['email_or_username_or_phone_number'],
                        'user_id': l_data.user_id
                    }
                    result = getExistCheckFilterData(paramList)
                    if result == True:
                        paramList={
                            'table_id': 48,
                            'column_data': data['email_or_username_or_phone_number'],
                            'user_id': l_data.user_id
                        }
                        otp_check_email = excuteGetData(paramList) 
                        paramList={
                            'table_id': 48,
                            'table_ref_id': otp_check_email.table_ref_id,
                            'user_id': otp_check_email.user_id
                        }
                        otp_check = excuteGetData(paramList)
                        count = 0
                        for i in otp_check:
                            if i.table_id==48 and i.table_col_id==2 and i.column_name=="user_otp" and i.table_ref_id==otp_check_email.table_ref_id and i.user_id==otp_check_email.user_id:
                                paramList={
                                    'table_id': i.table_id,
                                    'table_col_id': i.table_col_id,
                                    'column_name': i.column_name,
                                    'table_ref_id': otp_check_email.table_ref_id,
                                    'user_id': otp_check_email.user_id
                                }
                                otp_update = excuteGetData(paramList)
                                otp_update.column_data=user_otp
                                otp_update.save()
                                count=count+1
                                
                                
                            if i.table_id==48 and i.table_col_id==4 and i.column_name=="timestamp" and i.table_ref_id==otp_check_email.table_ref_id and i.user_id==otp_check_email.user_id:
                                paramList={
                                    'table_id': i.table_id,
                                    'table_col_id': i.table_col_id,
                                    'column_name': i.column_name,
                                    'table_ref_id': otp_check_email.table_ref_id,
                                    'user_id': otp_check_email.user_id
                                }
                                cts_update = excuteGetData(paramList) 
                                cts_update.column_data=cts
                                cts_update.save()
                                count=count+1
                            
                            if count == 2:
                                # send_user_otp_mail(email, user_otp, cts)
                                # return UserSignIn(result=True, otp=user_otp) 
                                paramList={
                                    'table_id': 47,
                                    'table_ref_id': l_data.table_ref_id
                                }
                                user_table_data1 = getFilterData(paramList) 
                                paramList={
                                    'table_id': 48,
                                    'table_ref_id': l_data.table_ref_id
                                }
                                user_otp_table_data1 = getFilterData(paramList) 
                                user_table_data = DynamicTableData(user_table_data1) 
                                user_otp_table_data = DynamicTableData(user_otp_table_data1) 
                                return user_table_data, user_otp_table_data, True, "Data Fetch Successfully" 
                            
                    else:    
                        paramList={
                            'table_id': 48,
                            'table_col_id': 1,
                            'user_id': l_data.user_id,
                            'column_data': data['email_or_username_or_phone_number'], 
                            'table_ref_id': l_data.table_ref_id, 
                            'col_data_type': "String", 
                            'column_name': 'user_email'
                        }
                        userPassDetailEmail = excuteCreateData(paramList) 
                        paramList={
                            'table_id': 48,
                            'table_col_id': 2,
                            'user_id': l_data.user_id,
                            'column_data': user_otp, 
                            'table_ref_id': l_data.table_ref_id, 
                            'col_data_type': "String", 
                            'column_name': 'user_otp'
                        }
                        userPassDetailOtp = excuteCreateData(paramList) 
                        paramList={
                            'table_id': 48,
                            'table_col_id': 3,
                            'user_id': l_data.user_id,
                            'column_data': 'tokenabc', 
                            'table_ref_id': l_data.table_ref_id, 
                            'col_data_type': "String", 
                            'column_name': 'user_token'
                        }
                        userPassDetailToken = excuteCreateData(paramList) 
                        paramList={
                            'table_id': 48,
                            'table_col_id': 4,
                            'user_id': l_data.user_id,
                            'column_data': cts, 
                            'table_ref_id': l_data.table_ref_id, 
                            'col_data_type': "DateTimeField", 
                            'column_name': 'timestamp'
                        }
                        userPassDetailCTS = excuteCreateData(paramList) 
                        paramList={
                            'table_id': 47,
                            'table_ref_id': l_data.table_ref_id
                        }
                        user_table_data1 = getFilterData(paramList) 
                        paramList={
                            'table_id': 48,
                            'table_ref_id': l_data.table_ref_id
                        }
                        user_otp_table_data1 = getFilterData(paramList) 
                        user_table_data = DynamicTableData(user_table_data1) 
                        user_otp_table_data = DynamicTableData(user_otp_table_data1) 
                        return user_table_data, user_otp_table_data, True, "Data Fetch Successfully" 
          
                       
                else:
                    # return UserSignIn(result=False, otp="")
                    return [], [], False, "Your account doesn't active and email verified.Please email verified."
            else:
                return [], [], False, "Your account doesn't active and email verified.Please email verified."
        else:
            return [], [], False, "Email or Password don't match. Please try again valid email and password."
    except Exception as error:
        return [], [], False, f"Something errors or {error}"


def UserSignInFunction(data):
    try:
        email = data['email']
        password = data['password']
        APICALLFUNCTION('UserSignIn mutation', 'null')
        email_detail = excuteGetData({
            'table_data_id': None,
            'table_id': 1,
            'table_col_id': None,
            'column_name': None,
            'column_data': email,
            'col_data_type': None,
            'table_ref_id': None,
            'tab_rel_id': None,
            'user_id': None,
            'user_db': None
        }) 
        print("4161 email_detail", email_detail)
        # Table_data_info.objects.get(column_data=email, table_id=1)
        password_detail = excuteGetData({
            'table_data_id': None,
            'table_id': 1,
            'table_col_id': None,
            'column_name': 'password',
            'column_data': password,
            'col_data_type': None,
            'table_ref_id': email_detail.table_ref_id,
            'tab_rel_id': None,
            'user_id': email_detail.user_id,
            'user_db': None
        }) 
        
        print("4171 password_detail", password_detail)
        if email_detail.table_ref_id==password_detail.table_ref_id and email_detail.user_id==password_detail.user_id:
            flag_check = getFilterData({
                'table_data_id': None,
                'table_id': 1,
                'table_col_id': None,
                'column_name': None,
                'column_data': None,
                'col_data_type': None,
                'table_ref_id': email_detail.table_ref_id,
                'tab_rel_id': None,
                'user_id': email_detail.user_id,
                'user_db': None
            }) 
            # Table_data_info.objects.filter(table_ref_id=email_detail.table_ref_id, user_id=email_detail.user_id, table_id=1)
            print("4197 flag_check", flag_check)
            email_active = []
            user_active = []
            for i in flag_check:
                if i.column_name=="is_email_verified" and i.column_data=="True" and i.table_ref_id==email_detail.table_ref_id and i.user_id==email_detail.user_id and i.table_col_id==6:
                    email_active.append(i.column_data)
                if i.column_name=="is_active" and i.column_data=="True" and i.table_ref_id==email_detail.table_ref_id and i.user_id==email_detail.user_id and i.table_col_id==4:
                    user_active.append(i.column_data)
                                 
            if email_active and user_active:
                if email_active[0]=="True" and user_active[0]=="True":
                    user_otp=generateOTP()
                    cts = CurrentTimeStand()
                    result = getExistCheckFilterData({
                        'table_data_id': None,
                        'table_id': 2,
                        'table_col_id': None,
                        'column_name': None,
                        'column_data': email,
                        'col_data_type': None,
                        'table_ref_id': None,
                        'tab_rel_id': None,
                        'user_id': email_detail.user_id,
                        'user_db': None
                    })
                    print("4221 result", result)
                    # if Table_data_info.objects.filter(column_data=email, user_id=email_detail.user_id, table_id=2).exists():
                    if result == True:
                        otp_check_email = excuteGetData({
                            'table_data_id': None,
                            'table_id': 2,
                            'table_col_id': None,
                            'column_name': None,
                            'column_data': email,
                            'col_data_type': None,
                            'table_ref_id': None,
                            'tab_rel_id': None,
                            'user_id': email_detail.user_id,
                            'user_db': None
                        }) 
                        print("4235 otp_check_email", otp_check_email)
                        # Table_data_info.objects.get(column_data=email, user_id=email_detail.user_id, table_id=2)
                        otp_check = getFilterData({
                            'table_data_id': None,
                            'table_id': 2,
                            'table_col_id': None,
                            'column_name': None,
                            'column_data': None,
                            'col_data_type': None,
                            'table_ref_id': otp_check_email.table_ref_id,
                            'tab_rel_id': None,
                            'user_id': otp_check_email.user_id,
                            'user_db': None
                        })
                        print("4235 otp_check", otp_check)
                        # Table_data_info.objects.filter(table_ref_id=otp_check_email.table_ref_id, user_id=otp_check_email.user_id, table_id=2)
                        count = 0
                        for i in otp_check:
                            if i.table_id==2 and i.table_col_id==2 and i.column_name=="user_otp" and i.table_ref_id==otp_check_email.table_ref_id and i.user_id==otp_check_email.user_id:
                                paramList={
                                    'table_data_id': i.table_data_id,
                                    'table_id': i.table_id,
                                    'table_col_id': i.table_col_id,
                                    'column_name': i.column_name,
                                    'column_data': None,
                                    'col_data_type': None,
                                    'table_ref_id': None,
                                    'tab_rel_id': None,
                                    'user_id': None,
                                    'user_db': None
                                }
                                updateList={
                                    'column_data': user_otp
                                }
                                otp_update = excuteUpdateData(paramList, updateList)
                                print("4264 otp_update", otp_update)
                                # # otp_update = Table_data_info.objects.get(table_data_id=i.table_data_id, table_id=i.table_id, table_col_id=i.table_col_id, column_name=i.column_name, table_ref_id=otp_check_email.table_ref_id, user_id=otp_check_email.user_id)
                                # otp_update.column_data=user_otp
                                # otp_update.save()
                                if otp_update == True:
                                    count=count+1
                                
                                
                            if i.table_id==2 and i.table_col_id==3 and i.column_name=="timestamp" and i.table_ref_id==otp_check_email.table_ref_id and i.user_id==otp_check_email.user_id:
                                paramList={
                                    'table_data_id': i.table_data_id,
                                    'table_id': i.table_id,
                                    'table_col_id': i.table_col_id,
                                    'column_name': i.column_name,
                                    'column_data': None,
                                    'col_data_type': None,
                                    'table_ref_id': None,
                                    'tab_rel_id': None,
                                    'user_id': None,
                                    'user_db': None
                                }
                                updateList={
                                    'column_data': cts
                                }
                                cts_update = excuteUpdateData(paramList, updateList)
                                print("4264 cts_update", cts_update)
                                # # Table_data_info.objects.get(table_id=i.table_id, table_col_id=i.table_col_id, column_name=i.column_name, table_ref_id=otp_check_email.table_ref_id, user_id=otp_check_email.user_id)
                                # cts_update.column_data=cts
                                # cts_update.save()
                                if cts_update == True:
                                    count=count+1
                            
                            if count == 2:
                                # send_user_otp_mail(email, user_otp, cts)
                                return [], user_otp, True, "success"    
                            
                    else:
                        userPassDetailEmail = excuteCreateData({
                            'table_data_id': None,
                            'table_id': 2,
                            'table_col_id': 1,
                            'column_name': 'user_email',
                            'column_data': email,
                            'col_data_type': "String",
                            'table_ref_id': email_detail.table_ref_id,
                            'tab_rel_id': None,
                            'user_id': email_detail.user_id,
                            'user_db': None
                        })  
                        print("4305 userPassDetailEmail", userPassDetailEmail)  
                        # Table_data_info(table_id=2, table_col_id=1, user_id=email_detail.user_id, column_data=email, table_ref_id=email_detail.table_ref_id, col_data_type="String", column_name='user_email') 
                        # userPassDetailEmail.save()
                        userPassDetailOtp = excuteCreateData({
                            'table_data_id': None,
                            'table_id': 2,
                            'table_col_id': 2,
                            'column_name': 'user_otp',
                            'column_data': user_otp,
                            'col_data_type': "String",
                            'table_ref_id': email_detail.table_ref_id,
                            'tab_rel_id': None,
                            'user_id': email_detail.user_id,
                            'user_db': None
                        })
                        print("4319 userPassDetailOtp", userPassDetailOtp) 
                        # Table_data_info(table_id=2, table_col_id=2, user_id=email_detail.user_id, column_data=user_otp, table_ref_id=email_detail.table_ref_id, col_data_type="String", column_name='user_otp') 
                        # userPassDetailOtp.save()
                        userPassDetailCTS = excuteCreateData({
                            'table_data_id': None,
                            'table_id': 2,
                            'table_col_id': 3,
                            'column_name': 'timestamp',
                            'column_data': cts,
                            'col_data_type': "DateTimeField",
                            'table_ref_id': email_detail.table_ref_id,
                            'tab_rel_id': None,
                            'user_id': email_detail.user_id,
                            'user_db': None
                        })
                        # print("4333 userPassDetailCTS", userPassDetailCTS)
                        # Table_data_info(table_id=2, table_col_id=3, user_id=email_detail.user_id, column_data=cts, table_ref_id=email_detail.table_ref_id, col_data_type="DateTimeField", column_name='timestamp') 
                        # userPassDetailCTS.save()
                        userPassDetailToken = excuteCreateData({
                            'table_data_id': None,
                            'table_id': 2,
                            'table_col_id': 4,
                            'column_name': 'user_token',
                            'column_data': 'tokenabc',
                            'col_data_type': "String",
                            'table_ref_id': email_detail.table_ref_id,
                            'tab_rel_id': None,
                            'user_id': email_detail.user_id,
                            'user_db': None
                        })
                        print("4347 userPassDetailToken", userPassDetailToken)
                        # Table_data_info(table_id=2, table_col_id=4, user_id=email_detail.user_id, column_data='tokenabc', table_ref_id=email_detail.table_ref_id, col_data_type="String", column_name='user_token') 
                        # userPassDetailToken.save()
                        
        
                        # JsonLogFile(current_time)
                        
                        # return UserSignIn(result=True, otp=user_otp)
                        return [], user_otp, True, "success" 
                else:
                    # return UserSignIn(result=False, otp="")
                    return [], [], False, f"Something errors or Email or Password don't match" 
            else:
                return [], [], False, f"Something errors or Email or Password don't match"  
    except Exception as error:
        return [], [], False, f"Something errors or Email or Password don't match or {error}"   


def UserOtpCheckSignInFunction(data):
    try:
        email = data['email']
        user_otp = data['user_otp']
        user_email_otp = excuteGetData({
            'table_data_id': None,
            'table_id': 2,
            'table_col_id': 1,
            'column_name': None,
            'column_data': email,
            'col_data_type': None,
            'table_ref_id': None,
            'tab_rel_id': None,
            'user_id': None,
            'user_db': None
        }) 
        user_otp_check = excuteGetData({
            'table_data_id': None,
            'table_id': 2,
            'table_col_id': 2,
            'column_name': None,
            'column_data': user_otp,
            'col_data_type': None,
            'table_ref_id': user_email_otp.table_ref_id,
            'tab_rel_id': None,
            'user_id': user_email_otp.user_id,
            'user_db': None
        }) 
        if user_email_otp.table_ref_id==user_otp_check.table_ref_id and user_email_otp.user_id==user_otp_check.user_id and user_otp_check.column_data==user_otp:
            email_detail = excuteGetData({
                'table_data_id': None,
                'table_id': 1,
                'table_col_id': None,
                'column_name': None,
                'column_data': email,
                'col_data_type': None,
                'table_ref_id': None,
                'tab_rel_id': None,
                'user_id': None,
                'user_db': None
            })
            login = getFilterData({
                'table_data_id': None,
                'table_id': 1,
                'table_col_id': None,
                'column_name': None,
                'column_data': None,
                'col_data_type': None,
                'table_ref_id': email_detail.table_ref_id,
                'tab_rel_id': None,
                'user_id': email_detail.user_id,
                'user_db': None
            })
            # print("login", login)
            login_data = {}
            for m in login:
                # print("m", m.column_name, m.column_data)
                if m.column_name == 'user_id':
                    login_data['pk'] = m.pk
                    login_data[m.column_name] = m.column_data
                login_data[m.column_name] = m.column_data

            # login_data1.append(login_data)
                
                
            # print("TokenGen",  JWTTokenGenerator.generate_token(login_data))
            # print("TokenGen",  get_tokens_for_user(email_detail))
            token = JWTTokenGenerator.generate_token(login_data)
            # print("token", token)
            user_token_update = excuteUpdateData({
                'table_data_id': None,
                'table_id': 2,
                'table_col_id': 4,
                'column_name': 'user_token',
                'column_data': None,
                'col_data_type': None,
                'table_ref_id': email_detail.table_ref_id,
                'tab_rel_id': None,
                'user_id': email_detail.user_id,
                'user_db': None
            },{
                'column_data': token
            }
            )
                # print("user_token_update", user_token_update)
            if user_token_update == True:
                userData={
                    'login_data': login_data,
                    'token': token,
                }
                return userData, True, "message"
                # return UserOTPCheck(result=True, login=login)
            else:
                return [], False, f"Something errors or Email or User Otp don't match"
        else:
            return [], False, f"Something errors or Email or User Otp don't match"
    except Exception as error:
        return [], False, f"Something errors or Email or User Otp don't match or {error}"



def UserLoginFunction(data):
    try:
        paramList={
            'table_id': 47,
            'table_col_id': 1,
            'column_data': data['email_or_username_or_phone_number']
        }
        email_exist_check1 = getFilterData(paramList) 
        if email_exist_check1.count()==1:
            paramList={
                'table_id': 47,
                'table_col_id': 1,
                'column_data': data['email_or_username_or_phone_number']
            }
            email_exist_check = excuteGetData(paramList) 
            paramList={
                'table_id': 47,
                'table_ref_id': email_exist_check.table_ref_id,
                'column_data': data['password'],
                'user_id': email_exist_check.user_id,
                'column_name': 'password'
            }
            password_detail = excuteGetData(paramList)  
            user_data, otp_data, result, message = LoginCheck(data, email_exist_check, password_detail)
            return user_data, otp_data, result, message
        paramList={
            'table_id': 47, 
            'table_col_id': 2, 
            'column_data': data['email_or_username_or_phone_number']
        }    
        username_exist_check1 = getFilterData(paramList)
        if username_exist_check1.count()==1:
            paramList={
                'table_id': 47, 
                'table_col_id': 2, 
                'column_data': data['email_or_username_or_phone_number']
            }    
            username_exist_check = excuteGetData(paramList) 
            paramList={
                'table_id': 47,
                'table_ref_id': username_exist_check.table_ref_id,
                'column_data': data['password'],
                'user_id': username_exist_check.user_id,
                'column_name': 'password'
            }
            password_detail = excuteGetData(paramList) 
            user_data, otp_data, result, message = LoginCheck(data, email_exist_check, password_detail)
            return user_data, otp_data, result, message
        
        paramList={
            'table_id': 47, 
            'table_col_id': 3, 
            'column_data': data['email_or_username_or_phone_number']
        }    
        phone_exist_check1 = getFilterData(paramList) 
        if phone_exist_check1.count()==1:
            paramList={
                'table_id': 47, 
                'table_col_id': 3, 
                'column_data': data['email_or_username_or_phone_number']
            }    
            phone_exist_check = excuteGetData(paramList) 
            paramList={
                'table_id': 47,
                'table_ref_id': phone_exist_check.table_ref_id,
                'column_data': data['password'],
                'user_id': phone_exist_check.user_id,
                'column_name': 'password'
            }
            password_detail = excuteGetData(paramList)
            user_data, otp_data, result, message = LoginCheck(data, email_exist_check, password_detail)
            return user_data, otp_data, result, message
        
        return [], [], False, "Email or Password don't match. Please try again valid email and password."
    except Exception as error:
        return [], [],False, f"Something errors or Email or Password don't match or {error}"
    

def UserOTPCheckFunction(data):
    try:
        paramList={
            'table_id': 48, 
            'table_col_id': 1, 
            'column_data': data['email_or_username_or_phone_number']
        }    
        user_email_otp = excuteGetData(paramList)
        paramList={
            'table_id': 48,
            'table_col_id': 2,
            'table_ref_id': user_email_otp.table_ref_id,
            'column_data': data['user_otp'],
            'user_id': user_email_otp.user_id
        }
        user_otp_check = excuteGetData(paramList) 
        if user_email_otp.table_ref_id==user_otp_check.table_ref_id and user_email_otp.user_id==user_otp_check.user_id and user_otp_check.column_data==data['user_otp']:
            paramList={
                'table_id': 47,
                'column_data': data['email_or_username_or_phone_number']
            }
            email_detail = excuteGetData(paramList) 
            paramList={
                'table_id': 47,
                'table_ref_id': email_detail.table_ref_id, 
                'user_id': email_detail.user_id
            }
            login = getFilterData(paramList)
            # print("login", login)
            login_data = {}
            for m in login:
                # print("m", m.column_name, m.column_data)
                if m.column_name == 'user_id':
                    login_data['pk'] = m.pk
                    login_data[m.column_name] = m.column_data
                login_data[m.column_name] = m.column_data

            token = JWTTokenGenerator.generate_token(login_data)
            paramList={
                'table_id': 48,
                'table_col_id': 3, 
                'column_name': 'user_token', 
                'user_id': email_detail.user_id
            }
            user_token_update = excuteGetData(paramList) 
            user_token_update.save()
            login_data['token']=token
            return login_data, True, 'Login Successfully Done.'
        else:
            return [], False, 'Please Valid Email and OTP.'
    except Exception as error:
        return [], False, f"Something errors or Please Valid Email and OTP or {error}"


def UserProfileUpdateFunction(data):
    try:
        # print("1456 data", data)
        paramList={
            'table_id': 47,
            'user_id': data['user_id']
        }
        user_exist = getFilterData(paramList)
        # print("1458 user_exist", user_exist)
        user_table_ref_id=0
        for user in user_exist:
            user_table_ref_id=user.table_ref_id

            if user.table_col_id == 2 and user.column_name=='username' and data['username'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                username_update = excuteGetData(paramList)
                username_update.column_data= data['username']
                username_update.save()

            if user.table_col_id == 3 and user.column_name=='phone_number' and data['phone_number'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                phone_number_update = excuteGetData(paramList)
                phone_number_update.column_data= data['phone_number']
                phone_number_update.save()

            if user.table_col_id == 4 and user.column_name=='first_name' and data['first_name'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                first_name_update = excuteGetData(paramList)
                first_name_update.column_data= data['first_name']
                first_name_update.save()
                
            if user.table_col_id == 5 and user.column_name=='last_name' and data['last_name'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                last_name_update = excuteGetData(paramList)
                last_name_update.column_data= data['last_name']
                last_name_update.save()

            if user.table_col_id == 16 and user.column_name=='country' and data['country'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                country_update = excuteGetData(paramList)
                country_update.column_data= data['country']
                country_update.save()

            # if user.table_col_id == 17 and user.column_name=='city' and data['city'] !="":
            #     city_update = Table_data_info2.objects.get(table_data_id=user.table_data_id, table_id=47, table_col_id=user.table_col_id, column_name=user.column_name)
            #     city_update.column_data= data['city']
            #     city_update.save()
                
            if user.table_col_id == 18 and user.column_name=='state' and data['state'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                state_update = excuteGetData(paramList)
                state_update.column_data= data['state']
                state_update.save()
                
            if user.table_col_id == 19 and user.column_name=='zipcode' and data['zipcode'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                zipcode_update = excuteGetData(paramList)
                zipcode_update.column_data= data['zipcode']
                zipcode_update.save()
                
            if user.table_col_id == 20 and user.column_name=='user_profile_picture' and data['user_profile_picture'] !="":
                paramList={
                    'table_data_id': user.table_data_id,
                    'table_id': 47,
                    'table_col_id': user.table_col_id,
                    'column_name': user.column_name,
                }
                user_profile_picture_update =  excuteGetData(paramList)
                user_profile_picture_update.column_data= data['user_profile_picture']
                user_profile_picture_update.save()
        
        
        paramList={
            'table_id': 47,
            'table_ref_id': user_table_ref_id
        }
        table_data = getFilterData(paramList)
        d_data = DynamicTableData(table_data)
        return d_data, True, "User Profile Updated Successfully."

    except Exception as error:
        return [], False, f"Something errors or {error}"

        
def ForgotPasswordEmailSendAndCheckFunction(data):
    try:
        paramList={
            'table_id': 47,
            'table_col_id': 1,
            'column_data': data['email_or_username_or_phone_number']
        }
        user_email_exist = excuteGetData(paramList)
        # print("1454 user_email_exist.count", user_email_exist.count())
        paramList={
            'table_id': 47,
            'table_ref_id': user_email_exist.table_ref_id
        }
        user_data_exist = getFilterData(paramList)
        user_data = DynamicTableData(user_data_exist)
        if len(user_data)!=0:
            try:
                if user_data[0]['is_active'] == "True" and user_data[0]['is_email_verified'] == "True":
                    return True, 'Email Valid and Please Send Mail.'
            except:
                return False, f"Email is not valid. Please register valid email try again"
        else:
            return False, 'Email is not valid. Please register valid email try again.'
    except Exception as error:
        return False, f"Something errors or Email is not found and Please register valid email try again. or {error}"

def ForgotPasswordChangeByEmailFunction(data):
    try:
        new_password = data['newPassword']
        confirm_password = data['confirmNewPassword']

        paramList={
            'table_id': 47,
            'table_col_id': 1,
            'column_data': data['email_or_username_or_phone_number']
        }
        result = getFirstCheckFilterData(paramList)
        if result == True:
            return False, 'Email is not valid. Please register valid email try again.'            

        if new_password != confirm_password:
            return False, 'new password and confirm password donot match'            

        paramList={
            'table_id': 47,
            'table_col_id': 1,
            'column_data': data['email_or_username_or_phone_number']
        }
        user_email_exist = excuteGetData(paramList)
        paramList={
            'table_id': 47,
            'table_ref_id': user_email_exist.table_ref_id,
            'user_id': user_email_exist.user_id
        }
        user_data_exist = getFilterData(paramList)
        user_data = DynamicTableData(user_data_exist)
        if len(user_data)!=0:
            try:
                if user_data[0]['is_active'] == "True" and user_data[0]['is_email_verified'] == "True":
                    for i in user_data_exist:
                        if i.table_col_id==7 and i.column_name=="password":
                            paramList={
                                'table_id': 47,
                                'table_col_id': i.table_col_id,
                                'column_data': i.column_data,
                                'column_name': i.column_name,
                                'table_ref_id': i.table_ref_id,
                                'user_id': i.user_id
                            }
                            password_change = excuteGetData(paramList)
                            password_change.column_data=new_password
                            password_change.save()

                            return True, 'Your password change successfully.Please try login account with your change password'
                else:
                    return False, f"Your account is not active. Please register valid email try again"
            except:
                return False, f"Email is not valid. Please register valid email try again"
        else:
            return False, 'Email is not valid. Please register valid email try again.'
    except Exception as error:
        return False, f"Something errors or Email is not found and Please register valid email try again. or {error}"


def ChangePasswordByEmailFunction(data):
    try:
        old_password = data['currentPassword']
        new_password = data['newPassword']
        confirm_password = data['confirmPassword']

        paramList={
           'table_id': 47, 
           'table_col_id': 1, 
           'column_data': data['email_or_username_or_phone_number'] 
        }
        result = getFirstCheckFilterData(paramList)
        if result == True:
            return False, 'Email is not valid. Please register valid email try again.'
                
        if old_password:
            paramList={
                'table_id': 47,
                'table_col_id': 1,
                'column_data': data['email_or_username_or_phone_number']
            }
            user = excuteGetData(paramList)

            paramList={
                'table_id': 47,
                'table_col_id': 7,
                'column_data': old_password, 
                'table_ref_id': user.table_ref_id, 
                'user_id': user.user_id
            }
            dataFilter = getFilterData(paramList)
            if not dataFilter:
                return False, 'Old password is not valid, Please enter your valid old password'   
                
        if new_password != confirm_password:
            return False, 'new password and confirm password donot match'               

        paramList={
            'table_id': 47, 
            'table_col_id': 1, 
            'column_data': data['email_or_username_or_phone_number']
        }
        user_email_exist = excuteGetData(paramList)
        paramList={
            'table_id': 47, 
            'table_ref_id': user_email_exist.table_ref_id, 
            'user_id': user_email_exist.user_id
        }
        user_data_exist = getFilterData(paramList) 
        user_data = DynamicTableData(user_data_exist)
        if len(user_data)!=0:
            try:
                if user_data[0]['is_active'] == "True" and user_data[0]['is_email_verified'] == "True":
                    for i in user_data_exist:
                        if i.table_col_id==7 and i.column_name=="password":
                            paramList={
                                'table_id': 47, 
                                'table_col_id': i.table_col_id, 
                                'column_data': i.column_data, 
                                'column_name': i.column_name, 
                                'table_ref_id': i.table_ref_id, 
                                'user_id': i.user_id
                            }
                            password_change = excuteGetData(paramList)
                            password_change.column_data=new_password
                            password_change.save()

                            return True, 'Your password change successfully.Please try login account with your change password'
                else:
                    return False, f"Your account is not active. Please register valid email try again"
            except:
                return False, f"Email is not valid. Please register valid email try again"
        else:
            return False, 'Email is not valid. Please register valid email try again.'
    except Exception as error:
        return False, f"Something errors or Email is not found and Please register valid email try again. or {error}"

def TableColInfoCreateFunction(data):
    try:
        db = 1
        try:
            db = DatabaseSetUpFunction(data['user_db'])
        except:
            db = 1
        result, message = CreateJsonDataTableColInfo(db, data)
        return result, message
        
    except Exception as error:
        # return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  
        return False, f'Something errors or {error}'


def TableInfoDtlCreateFunction(data):
    try:
        db = 1
        try:
            db = DatabaseSetUpFunction(data['user_db'])
        except:
            db = 1

        fileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl{db}.json'
        # ChangeLogFunction(folder_path=f'/media/upload_file/user_data/table_info_dtl{db}.json', api_url=main_url+f'/media/upload_file/user_data/table_info_dtl{db}.json')
        if os.path.isfile(fileName):
            f = open(fileName)
            json_data = json.load(f)
            table_info_dtl_data = json_data[f'table_info_dtl{db}']
            if any(
                x['table_name'] == data['table_name']
                and x['user_id'] == data['user_id']
                for x in table_info_dtl_data
            ):
                return False,  f'Table Name already existed.'
              
            new_data = {
                "table_id": len(table_info_dtl_data)+1,
                "table_name": data['table_name'],
                "table_description": data['table_description'],
                "table_type": data['table_type'],
                "user_id": data['user_id'],
            }

            write_json(new_data, fileName, f"table_info_dtl{db}")
            return True, f'Json Table Created Successfully.'
        return False, f'Something Wrong.'
        

    except Exception as error:
        # return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  
        return False, f'Something errors or {error}'
    

def PageDeleteAPIFunction(userId, table_id, table_col_id, page_name):
    try:
        page_data = getFilterData({
            'table_data_id': None,
            'table_id': table_id,
            'table_col_id': table_col_id,
            'column_name': None,
            'column_data': page_name,
            'col_data_type': None,
            'table_ref_id': None,
            'tab_rel_id': None,
            'user_id': userId,
            'user_db': userId
        })
        # print("page_data", page_data)
        if len(page_data) != 0:
            for ap in page_data:
                # print("columname columndata", ap.column_name, ap.column_data)
                try:
                    page = getFilterData({
                        'table_data_id': None,
                        'table_id': 642,
                        'table_col_id': 5,
                        'column_name': None,
                        'column_data': ap.column_data,
                        'col_data_type': None,
                        'table_ref_id': None,
                        'tab_rel_id': None,
                        'user_id': userId,
                        'user_db': userId
                    })
                    for p in page:
                        page_dk = getFilterData({
                            'table_data_id': None,
                            'table_id': 642,
                            'table_col_id': None,
                            'column_name': None,
                            'column_data': None,
                            'col_data_type': None,
                            'table_ref_id': p.table_ref_id,
                            'tab_rel_id': None,
                            'user_id': userId,
                            'user_db': userId
                        })
                        if len(page_dk)!=0:
                            for pdk in page_dk:
                                pdk.delete()
                except:
                    print("except")
                else:
                    page_d = getFilterData({
                        'table_data_id': None,
                        'table_id': table_id,
                        'table_col_id': None,
                        'column_name': None,
                        'column_data': None,
                        'col_data_type': None,
                        'table_ref_id': ap.table_ref_id,
                        'tab_rel_id': None,
                        'user_id': userId,
                        'user_db': userId
                    })
                    if len(page_d)!=0:
                        for pd in page_d:
                            pd.delete()
            return True 
        return False   
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  



def PageDataClearAPIFunction(userId, table_id, table_col_id):
    try:

        sections = {}
        items = []
        refId = []
        page_data = getFilterData({
            'table_data_id': None,
            'table_id': table_id,
            'table_col_id': table_col_id,
            'column_name': None,
            'column_data': None,
            'col_data_type': None,
            'table_ref_id': None,
            'tab_rel_id': None,
            'user_id': userId,
            'user_db': userId
        })
        for ap in page_data:
            # print("columname columndata", ap.column_name, ap.column_data)
            if ap.column_data.lower() == "true":
                # paramList={
                #     'table_data_id': ap.table_data_id 
                # }
                # data_update = excuteGetData(paramList)
                # data_update.column_data = "false"
                # data_update.save()
                excuteUpdateData({
                    'table_data_id': ap.table_data_id,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': userId,
                    'user_db': userId
                },{
                    'column_data': "false"
                })
        return True 
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  


def PageWiseDataShowAPIFunction(userId, page_name):
    try:
        sections = {}
        items = []
        refId = []

        # print("1884 PageWiseDataShowAPIFunction db1")
        # paramList={
        #     'table_id': 642, 
        #     'column_data': page_name
        # }
        pageData1 = getFilterData({
            'table_data_id': None,
            'table_id': 642,
            'table_col_id': None,
            'column_name': None,
            'column_data': page_name,
            'col_data_type': None,
            'table_ref_id': None,
            'tab_rel_id': None,
            'user_id': userId,
            'user_db': userId
        })
        page_data =  pageData1[0]
        # print("1886 page_data", page_data)
        # paramList={
        #     'table_ref_id': page_data.table_ref_id
        # }
        all_page = getFilterData({
            'table_data_id': None,
            'table_id': 642,
            'table_col_id': None,
            'column_name': None,
            'column_data': None,
            'col_data_type': None,
            'table_ref_id': page_data.table_ref_id,
            'tab_rel_id': None,
            'user_id': userId,
            'user_db': userId
        })
        # print("1887 all_page", all_page)
        for ap in all_page:
                # print("columname columndata", ap.column_name, ap.column_data)
                if ap.column_name == 'card_id':
                    # paramList={
                    #     'table_id': 534, 
                    #     'column_data': ap.column_data
                    # }
                    card_data = excuteGetData({
                        'table_data_id': None,
                        'table_id': 534,
                        'table_col_id': None,
                        'column_name': None,
                        'column_data': ap.column_data,
                        'col_data_type': None,
                        'table_ref_id': None,
                        'tab_rel_id': None,
                        'user_id': userId,
                        'user_db': userId
                    })
                    # paramList={
                    #     'table_ref_id': card_data.table_ref_id
                    # }
                    card_data_filter = getFilterData({
                        'table_data_id': None,
                        'table_id': 534,
                        'table_col_id': None,
                        'column_name': None,
                        'column_data': None,
                        'col_data_type': None,
                        'table_ref_id': card_data.table_ref_id,
                        'tab_rel_id': None,
                        'user_id': userId,
                        'user_db': userId
                    })
                    # print("card_data_filter", card_data_filter)
                    items = DynamicTableData(card_data_filter)
        return items
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  

def GETDYNAMICJSONTABLEDATAINFOPIFunction(table_id, user_id):
    try:
        db = 1
        try:
            db = DatabaseSetUpFunction(user_id)
        except:
            db = 1
        items = []
        UserTableDatafileName = main_media_url+f'/media/upload_file/user_data/user_table_data{db}.json'
        if os.path.isfile(UserTableDatafileName):
            f = open(UserTableDatafileName)
            json_data = json.load(f)
            items = json_data[str(user_id)][str(table_id)]
        return items    
    except Exception as error:
        return []

def without_keys(d, keys):
    return {x: d[x] for x in d if x not in keys}

def UPDATEDYNAMICTABLEDATAINFOPIFunction(table_data):
    try:
        for td in table_data:
            remove_key_td = without_keys(td, ['id', 'table_id', 'table_ref_id', 'tab_rel_id', 'user_id'])
            length_of_update_key = len(remove_key_td)
            count = 0
            for key, value in remove_key_td.items():
                try:
                    paramList={
                        'table_id': td['table_id'], 
                        'table_ref_id': td['table_ref_id'], 
                        'column_name': key
                    }
                    table_id_ref_data = excuteGetData(paramList) 
                    table_id_ref_data.column_data = value
                    table_id_ref_data.save()
                    count +=1 
                except Exception as error:
                    if  length_of_update_key >= count:
                        paramList={
                            'table_id': td['table_id'], 
                            'column_name': key
                        }
                        table_id_info_col_data = excuteGetData(paramList)
                        paramList={
                           'table_id': td['table_id'], 
                           'table_col_id': table_id_info_col_data.table_col_id, 
                           'column_data': value, 
                           'column_name': key, 
                           'table_ref_id': td['table_ref_id'], 
                           'tab_rel_id': td['tab_rel_id'], 
                           'user_id': td['user_id'] 
                        } 
                        excuteCreateData(paramList)
        return True
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  



def GETDYNAMICTABLEDATAINFOPI2Function(table_id):
    try:
        sections = {}
        items = []
        refId = []
        api_name_value = getFilterData({
            'table_data_id': None,
            'table_id': table_id,
            'table_col_id': None,
            'column_name': None,
            'column_data': None,
            'col_data_type': None,
            'table_ref_id': None,
            'tab_rel_id': None,
            'user_id': None
        })
        items = DynamicTableData(api_name_value)
        return items
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  

def GETDYNAMICTABLEDATAINFOPIFunction(table_id):
    try:
        sections = {}
        items = []
        refId = []
        paramList={
            'table_id': table_id
        }
        api_name_value = getFilterData(paramList)
        items = DynamicTableData(api_name_value)
        return items
    except Exception as error:
        return Response({'status': status.HTTP_400_BAD_REQUEST, 'message':f'Something errors or {error}'}, status=status.HTTP_400_BAD_REQUEST)  

#two layer dynamic data insert json
def insert_data(data, key1, key2, new_entry):
    """
    Inserts new_entry into the nested dictionary structure.
    If data is empty, it initializes it with the provided key structure.
    """
    
    if not data:  # If data is empty, initialize with the given structure
        data[key1] = {key2: [new_entry]}
    else:
        try:
            data[key1][key2].append(new_entry)
        except:
            if key1 not in data:
                data[key1] = {}
            if key2 not in data[key1]:
                data[key1][key2] = []
            
            data[key1][key2].append(new_entry)
    
    return data

# def FormBuilderDataSaveAPIFunctionDB1(form_data, type_data, dataSourceId, UserId, unique_table_ref_id):
#     try:
#         if type_data == 'Normal Type' and str(dataSourceId) == "json data":
#             UserTableDatafileName = main_media_url+f'/media/upload_file/user_data/user_table_data.json'
#             tableId = form_data['tableId']
#             exclude_keys = {'tableId'}
#             form_data_exlcude_table_id = {k: v for k, v in form_data.items() if k not in exclude_keys}
#             if os.path.isfile(UserTableDatafileName):
#                 f = open(UserTableDatafileName)
#                 json_data = json.load(f)
#                 updated_data = insert_data(json_data, UserId, str(tableId), form_data_exlcude_table_id)
#                 def write_json(new_data, filename=UserTableDatafileName):
#                     with open(filename, 'r+') as file:
#                         json.dump(new_data, file, indent=4)
#                 write_json(updated_data)  
                    
#          elif type_data == 'Normal Type':
#             f_data = Table_col_info.objects.filter(table_id=form_data['tableId'])
#             for fd in f_data: 
#                 if fd.column_name in form_data.keys():
#                     Table_data_info.objects.create(table_id=fd.table_id, table_col_id=fd.table_col_id, column_name=fd.column_name, column_data=form_data[fd.column_name], table_ref_id=unique_table_ref_id)

#         return True
#     except:
#         return False

# def FormBuilderDataSaveAPIFunctionDB2(form_data, type_data, dataSourceId, UserId, unique_table_ref_id):
#     try:
#         if type_data == 'Normal Type' and str(dataSourceId) == "json data":
#             UserTableDatafileName = main_media_url+f'/media/upload_file/user_data/user_table_data.json'
#             tableId = form_data['tableId']
#             exclude_keys = {'tableId'}
#             form_data_exlcude_table_id = {k: v for k, v in form_data.items() if k not in exclude_keys}
#             if os.path.isfile(UserTableDatafileName):
#                 f = open(UserTableDatafileName)
#                 json_data = json.load(f)
#                 updated_data = insert_data(json_data, UserId, str(tableId), form_data_exlcude_table_id)
#                 def write_json(new_data, filename=UserTableDatafileName):
#                     with open(filename, 'r+') as file:
#                         json.dump(new_data, file, indent=4)
#                 write_json(updated_data)  
                    
#          elif type_data == 'Normal Type':
#             f_data = Table_col_info2.objects.filter(table_id=form_data['tableId'])
#             for fd in f_data: 
#                 if fd.column_name in form_data.keys():
#                     Table_data_info2.objects.create(table_id=fd.table_id, table_col_id=fd.table_col_id, column_name=fd.column_name, column_data=form_data[fd.column_name], table_ref_id=unique_table_ref_id)

#         return True
#     except:
#         return False


def FormBuilderDataSaveAPIFunction(form_data, type_data, dataSourceId, UserId):
    try:
        unique_table_ref_id = generate_unique_random_number()
        # print("2048 form_data", form_data)
        # print("2049 dataSourceId", dataSourceId)
        
        # db = DatabaseSetUpFunction(userId)
        # functionCall = globals()[f"InsertAPIFucntion{db}"]        # Pass function as argument       
        # def call_func(func, *args, **kwargs):
        #     return func(*args, **kwargs)
        # result = call_func(functionCall, form_data, type_data, dataSourceId, UserId, unique_table_ref_id)
        # return result 
  

        # def FormBuilderDataSaveAPIFunctionDB1(form_data, type_data, dataSourceId, UserId, unique_table_ref_id):
        # if db == 1:
        if type_data == 'Normal Type' and str(dataSourceId) == "json data":
            db = 1
            try:
                db = DatabaseSetUpFunction(UserId)
            except:
                db = 1
            UserTableDatafileName = main_media_url+f'/media/upload_file/user_data/user_table_data{db}.json'
            tableId = form_data['tableId']
            exclude_keys = {'tableId'}
            form_data_exlcude_table_id = {k: v for k, v in form_data.items() if k not in exclude_keys}
            if os.path.isfile(UserTableDatafileName):
                f = open(UserTableDatafileName)
                json_data = json.load(f)
                # print("json_data", json_data)
                updated_data = insert_data(json_data, UserId, str(tableId), form_data_exlcude_table_id)
                # updated_data=InsertAPIFucntion(json_data, UserId, str(tableId), form_data_exlcude_table_id)
                # print(json.dumps(updated_data, indent=4))
                def write_json(new_data, filename=UserTableDatafileName):
                    with open(filename, 'r+') as file:
                        json.dump(new_data, file, indent=4)
                write_json(updated_data)  
                 
        elif type_data == 'Normal Type':
            f_data = getFilterData({
                'table_data_id': None,
                'table_id': form_data['tableId'],
                'table_col_id': None,
                'column_name': None,
                'column_data': None,
                'col_data_type': None,
                'table_ref_id': None,
                'tab_rel_id': None,
                'user_id': UserId,
                'user_db': UserId
            })
            for fd in f_data: 
                if fd.column_name in form_data.keys():
                    excuteCreateData({
                        'table_data_id': None,
                        'table_id': fd.table_id,
                        'table_col_id': fd.table_col_id,
                        'column_name': fd.column_name, 
                        'column_data': form_data[fd.column_name],
                        'col_data_type': None,
                        'table_ref_id': unique_table_ref_id,
                        'tab_rel_id': None,
                        'user_id': UserId,
                        'user_db': UserId 
                    })
        # def FormBuilderDataSaveAPIFunctionDB2(form_data, type_data, dataSourceId, UserId, unique_table_ref_id):
        # if db == 1:    
        #     if type_data == 'Normal Type' and str(dataSourceId) == "json data":
        #         UserTableDatafileName = main_media_url+f'/media/upload_file/user_data/user_table_data.json'
        #         tableId = form_data['tableId']
        #         exclude_keys = {'tableId'}
        #         form_data_exlcude_table_id = {k: v for k, v in form_data.items() if k not in exclude_keys}
        #         if os.path.isfile(UserTableDatafileName):
        #             f = open(UserTableDatafileName)
        #             json_data = json.load(f)
        #             # print("json_data", json_data)
        #             updated_data = insert_data(json_data, UserId, str(tableId), form_data_exlcude_table_id)
        #             # print(json.dumps(updated_data, indent=4))
        #             def write_json(new_data, filename=UserTableDatafileName):
        #                 with open(filename, 'r+') as file:
        #                     json.dump(new_data, file, indent=4)
        #             write_json(updated_data)      
        #     # if type_data == 'Normal Type' and str(dataSourceId) == "2":
        #     elif type_data == 'Normal Type':
        #         f_data = Table_col_info2.objects.filter(table_id=form_data['tableId'])
        #         for fd in f_data: 
        #             if fd.column_name in form_data.keys():
        #                 Table_data_info2.objects.create(table_id=fd.table_id, table_col_id=fd.table_col_id, column_name=fd.column_name, column_data=form_data[fd.column_name], table_ref_id=unique_table_ref_id)
        
        return True              
    except Exception as error:
        return False

def insert_data_extend(data, key1, key2, new_entry):
    if key1 not in data:
        data[key1] = {}

    if key2 not in data[key1]:
        data[key1][key2] = []   # ✅ initialize as list

    data[key1][key2].extend(new_entry)
    return data

def ExternalFileDataSaveAPIFunction(external_file_data, FileName, UserId):
    try:
        db = 1
        try:
            db = DatabaseSetUpFunction(UserId)
        except:
            db = 1
        UserTableDatafileName = main_media_url+f'/media/upload_file/json/extfile_data{db}.json'
        if os.path.isfile(UserTableDatafileName):
            f = open(UserTableDatafileName)
            json_data = json.load(f)
            updated_data = insert_data_extend(json_data, UserId, FileName, external_file_data)
            def write_json(new_data, filename=UserTableDatafileName):
                with open(filename, 'r+') as file:
                    json.dump(new_data, file, indent=4)
            write_json(updated_data)  
        return True              
    except Exception as error:
        return False


def ALLStartingPointAPIFunction(scalList, resultList):
    try:
        LeftSideSum=0
        RightSideSum=0
        LeftClosingPoint=0
        RightClosingPoint=0
        LeftSideSoldValue=0
        RightSideSoldValue=0
        DataList=[]
        for starting_point in scalList:
            for i in range(len(resultList)):
                # print("7515", i)
                item = resultList[i]
                # print("item", item)
                if len(str(item['Sold'])) != 0 and item['Sold'] !=0 and item["side"]== "left":
                    if item["type"] == "ES" and item["side"]== "left":
                        LeftSideSoldValue += (float(item['value']) - float(item['Sold']))*10
                    else:
                        LeftSideSoldValue += (float(item['value']) - float(item['Sold']))

                if len(str(item['Sold'])) != 0 and item['Sold'] !=0 and item["side"]== "right":
                    if item["type"] == "ES" and item["side"]== "right":
                        RightSideSoldValue += (float(item['value']) - float(item['Sold']))*10
                    else:
                        RightSideSoldValue += (float(item['value']) - float(item['Sold']))

                if item["type"] == "MES" and item["side"] == "left" and len(str(item['Sold'])) != 0 and item['Sold'] !=0:
                    LeftSideSum+=0     
                elif item["type"] == "MES" and  item["side"]== "left":
                    LeftSideSum += float(item['value'])
                    if float(item['point']) > float(starting_point):
                        LeftClosingPoint +=0
                    if float(item['point']) < float(starting_point):
                        LeftClosingPoint -= (abs(float(starting_point)-float(item['point'])))
                    

                if item["type"]  == "ES" and item["side"] == "left" and len(str(item['Sold'])) != 0 and item['Sold'] !=0:
                    LeftSideSum+=0  
                elif item["type"]  == "ES" and item["side"] == "left":
                    LeftSideSum += float(item['value']) * 10
                    if float(item['point']) > float(starting_point):
                        LeftClosingPoint +=0
                    if float(item['point']) < float(starting_point):
                        LeftClosingPoint -= (abs(float(starting_point)-float(item['point']))*10)

                if item["type"] == "ST" and item["side"] == "left" and len(str(item['Sold'])) != 0 and item['Sold'] !=0:
                    LeftSideSum+=0     
                elif item["type"]  == "ST" and  item["side"] == "left": 
                    LeftSideSum += 0
                    if float(item['point']) < float(starting_point):
                        LeftClosingPoint +=abs(float(starting_point)-float(item['point']))
                    # if float(item['point']) > float(starting_point):
                    #     LeftClosingPoint -= abs(float(starting_point)-float(item['point']))

                if item["type"]  == "MES" and  item["side"] == "right" and len(str(item['Sold'])) != 0 and item['Sold'] !=0:
                    RightSideSum+=0     
                elif item["type"]  == "MES" and  item["side"] == "right":
                    RightSideSum += float(item['value'])
                    if float(item['point']) < float(starting_point):
                        RightClosingPoint +=0
                    if float(item['point']) > float(starting_point):
                         RightClosingPoint -= (abs(float(starting_point)-float(item['point'])))

                if item["type"]  == "ES" and  item["side"] == "right" and len(str(item['Sold'])) != 0 and item['Sold'] !=0:
                    RightSideSum+=0     
                elif item["type"] == "ES" and  item["side"]== "right":
                    RightSideSum += float(item['value']) * 10
                    if float(item['point']) < float(starting_point):
                        RightClosingPoint +=0
                    if float(item['point']) > float(starting_point):
                        RightClosingPoint -= (abs(float(starting_point)-float(item['point']))*10)

                if item["type"]  == "ST" and  item["side"] == "right" and len(str(item['Sold'])) != 0 and item['Sold'] !=0:
                    RightSideSum+=0    
                elif item["type"]  == "ST" and  item["side"] == "right": 
                    RightSideSum += 0
                    if float(item['point']) > float(starting_point):
                        RightClosingPoint -=abs(float(starting_point)-float(item['point']))
                    if float(item['point']) < float(starting_point):
                        RightClosingPoint += abs(float(starting_point)-float(item['point']))
            
            DataList.append({
                'starting_point': starting_point,
                'LeftSideSum': LeftSideSum,
                'RightSideSum': RightSideSum,
                'TotalSum': LeftSideSum+RightSideSum,
                'LeftClosingPoint': LeftClosingPoint+LeftSideSoldValue,
                'RightClosingPoint': RightClosingPoint+RightSideSoldValue,
                'TotalClosingPoint': (LeftClosingPoint+LeftSideSoldValue)+(RightClosingPoint+RightSideSoldValue),
                'TotalGainPoint': (LeftSideSum+RightSideSum)+(LeftClosingPoint+RightClosingPoint),
                'TotalGainValue': ((LeftSideSum+RightSideSum)+(LeftClosingPoint+RightClosingPoint))*5,
                'TotalRelializedValue': round(((LeftSideSoldValue+RightSideSoldValue)*5), 2),
                'TotalSummaryValue': (((LeftSideSum+RightSideSum)+(LeftClosingPoint+RightClosingPoint))*5)+((LeftSideSoldValue+RightSideSoldValue)*5),
            })

            LeftSideSum=0
            RightSideSum=0
            LeftClosingPoint=0
            RightClosingPoint=0
            LeftSideSoldValue=0
            RightSideSoldValue=0
        return DataList              
    except Exception as error:
        return []
    

def GETBalanceSimulationByNameAPIFunction(name, user_email):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/balance_simulation.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['name'] == name and x['user_email'] == user_email ]
        return compareData              
    except Exception as error:
        return []

def StockStrategy1GroupNameAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def StockStrategy1DeleteDataAPIFunction(index, group_name, side_data):
    try:
        # print("4260 index, group_name, side_data", index, group_name, side_data)
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def StockStrategy1GroupNameTranAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def StockStrategy1DeleteDataTranAPIFunction(index, group_name, side_data):
    try:
        # print("4260 index, group_name, side_data", index, group_name, side_data)
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def StockStrategy1GroupNameCurrentAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []

def StockStrategy1GroupNameHistoryAPIFunction(group_name):
    try:
        fileName1 = main_media_url+f'/media/upload_file/investing/json/stock_strategy1.json'
        f1 = open(fileName1)
        data1 = json.load(f1)
        array_data1 = data1['data']
        compareData1 = [x for x in array_data1 if x['group'] != group_name ]
        file_data1={}
        with open(fileName1, 'w', encoding='utf-8') as file1:
            file_data1["data"]=compareData1
            json.dump(file_data1, file1, indent=4)

        fileName2 = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = [x for x in array_data2 if x['group'] != group_name ]
        file_data2={}
        with open(fileName2, 'w', encoding='utf-8') as file2:
            file_data2["data"]=compareData2
            json.dump(file_data2, file2, indent=4)

        fileName3 = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']
        compareData3 = [x for x in array_data3 if x['group'] != group_name ]
        file_data3={}
        with open(fileName3, 'w', encoding='utf-8') as file3:
            file_data3["data"]=compareData3
            json.dump(file_data3, file3, indent=4)
        return True             
    except Exception as error:
        return False


def StockStrategy1DeleteDataCurrentAPIFunction(index, group_name, side_data):
    try:
        # print("4260 index, group_name, side_data", index, group_name, side_data)
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []


def SPXStrategyGroupNameAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def SPXStrategyDeleteDataAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def SPXStrategyGroupNameTranAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def SPXStrategyDeleteDataTranAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def SPXStrategyGroupNameCurrentAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []

def history_data_func():
    fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy.json'
    f = open(fileName)
    data = json.load(f)
    array_data = data['data']
    compareData1 = generate_hierarchy_rows_spx(array_data, 'i')
    fileName2 = main_media_url+f'/media/upload_file/investing/json/spx_strategy_tran.json'
    f2 = open(fileName2)
    data2 = json.load(f2)
    array_data2 = data2['data']
    compareData2 = generate_hierarchy_rows_spx(array_data2, 't')
    fileName3 = main_media_url+f'/media/upload_file/investing/json/spx_strategy_current.json'
    f3 = open(fileName3)
    data3 = json.load(f3)
    array_data3 = data3['data']  
    CurrentDataPointValue = 0
    merge_data_summary_data1, as_of_now_total_return_sum_price, spx_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_spx(compareData1, compareData2, array_data3)
    summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_spx(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)
        
    spx_history_file = main_media_url+f'/media/upload_file/investing/json/spx_strategy_history.json'
    spx_f2 = open(spx_history_file)
    spx_history_data2 = json.load(spx_f2)
    spx_history_data = spx_history_data2['data']
    spx_history_data.append(history_section)
    history_file_data2={}
    with open(spx_history_file, 'w', encoding='utf-8') as histroy_file2:
        history_file_data2["data"]=spx_history_data
        json.dump(history_file_data2, histroy_file2, indent=4)

def SPXStrategyGroupNameHistoryAPIFunction(group_name):
    try:
        # history data save start
        history_data_func()
        
        # history data save end

        fileName1 = main_media_url+f'/media/upload_file/investing/json/spx_strategy.json'
        f1 = open(fileName1)
        data1 = json.load(f1)
        array_data1 = data1['data']
        compareData1 = [x for x in array_data1 if x['group'] != group_name ]
        file_data1={}
        with open(fileName1, 'w', encoding='utf-8') as file1:
            file_data1["data"]=compareData1
            json.dump(file_data1, file1, indent=4)

        fileName2 = main_media_url+f'/media/upload_file/investing/json/spx_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = [x for x in array_data2 if x['group'] != group_name ]
        file_data2={}
        with open(fileName2, 'w', encoding='utf-8') as file2:
            file_data2["data"]=compareData2
            json.dump(file_data2, file2, indent=4)

        fileName3 = main_media_url+f'/media/upload_file/investing/json/spx_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']
        # compareData3 = [x for x in array_data3 if x['group'] != group_name ]
        file_data3={}
        with open(fileName3, 'w', encoding='utf-8') as file3:
            # file_data3["data"]=compareData3
            file_data3["data"]=[]
            json.dump(file_data3, file3, indent=4)

        stock_history_file = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_history.json'
        stock_f2 = open(stock_history_file)
        stock_history_data2 = json.load(stock_f2)
        stock_history_data = stock_history_data2['data']

        spx_history_file = main_media_url+f'/media/upload_file/investing/json/spx_strategy_history.json'
        spx_f2 = open(spx_history_file)
        spx_history_data2 = json.load(spx_f2)
        spx_history_data = spx_history_data2['data']

        iwm_history_file = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_history.json'
        iwm_f2 = open(iwm_history_file)
        iwm_history_data2 = json.load(iwm_f2)
        iwm_history_data = iwm_history_data2['data']

        spy_history_file = main_media_url+f'/media/upload_file/investing/json/spy_strategy_history.json'
        spy_f2 = open(spy_history_file)
        spy_history_data2 = json.load(spy_f2)
        spy_history_data = spy_history_data2['data']

        qqq_history_file = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_history.json'
        qqq_f2 = open(qqq_history_file)
        qqq_history_data2 = json.load(qqq_f2)
        qqq_history_data = qqq_history_data2['data']

        history_data={
            'stock_history_data': stock_history_data,
            'spx_history_data': spx_history_data,
            'iwm_history_data': iwm_history_data,
            'spy_history_data': spy_history_data,
            'qqq_history_data': qqq_history_data,
        }
        all_history_data={}
        all_history_data_file = main_media_url+f'/media/upload_file/investing/json/all_strategy_history.json'
        with open(all_history_data_file, 'w', encoding='utf-8') as all_history_data_file1:
            all_history_data["data"]=history_data
            json.dump(all_history_data, all_history_data_file1, indent=4)  
            
        return True             
    except Exception as error:
        return False


def SPXStrategyDeleteDataCurrentAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def IWMStrategyGroupNameAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def IWMStrategyDeleteDataAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def IWMStrategyGroupNameTranAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def IWMStrategyDeleteDataTranAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def IWMStrategyGroupNameCurrentAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []

def iwm_history_data_func():
    fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy.json'
    f = open(fileName)
    data = json.load(f)
    array_data = data['data']
    compareData1 = generate_hierarchy_rows_iwm(array_data, 'i')
    fileName2 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_tran.json'
    f2 = open(fileName2)
    data2 = json.load(f2)
    array_data2 = data2['data']
    compareData2 = generate_hierarchy_rows_iwm(array_data2, 't')
    fileName3 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_current.json'
    f3 = open(fileName3)
    data3 = json.load(f3)
    array_data3 = data3['data']  
    CurrentDataPointValue = 0
    merge_data_summary_data1, as_of_now_total_return_sum_price, iwm_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_iwm(compareData1, compareData2, array_data3)
    summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_iwm(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)
        
    iwm_history_file = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_history.json'
    iwm_f2 = open(iwm_history_file)
    iwm_history_data2 = json.load(iwm_f2)
    iwm_history_data = iwm_history_data2['data']
    iwm_history_data.append(history_section)
    history_file_data2={}
    with open(iwm_history_file, 'w', encoding='utf-8') as histroy_file2:
        history_file_data2["data"]=iwm_history_data
        json.dump(history_file_data2, histroy_file2, indent=4)

def IWMStrategyGroupNameHistoryAPIFunction(group_name):
    try:
        # history data save start
        iwm_history_data_func()
        
        # history data save end

        fileName1 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy.json'
        f1 = open(fileName1)
        data1 = json.load(f1)
        array_data1 = data1['data']
        compareData1 = [x for x in array_data1 if x['group'] != group_name ]
        file_data1={}
        with open(fileName1, 'w', encoding='utf-8') as file1:
            file_data1["data"]=compareData1
            json.dump(file_data1, file1, indent=4)

        fileName2 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = [x for x in array_data2 if x['group'] != group_name ]
        file_data2={}
        with open(fileName2, 'w', encoding='utf-8') as file2:
            file_data2["data"]=compareData2
            json.dump(file_data2, file2, indent=4)

        fileName3 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']
        # compareData3 = [x for x in array_data3 if x['group'] != group_name ]
        file_data3={}
        with open(fileName3, 'w', encoding='utf-8') as file3:
            # file_data3["data"]=compareData3
            file_data3["data"]=[]
            json.dump(file_data3, file3, indent=4)

        stock_history_file = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_history.json'
        stock_f2 = open(stock_history_file)
        stock_history_data2 = json.load(stock_f2)
        stock_history_data = stock_history_data2['data']

        spx_history_file = main_media_url+f'/media/upload_file/investing/json/spx_strategy_history.json'
        spx_f2 = open(spx_history_file)
        spx_history_data2 = json.load(spx_f2)
        spx_history_data = spx_history_data2['data']

        iwm_history_file = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_history.json'
        iwm_f2 = open(iwm_history_file)
        iwm_history_data2 = json.load(iwm_f2)
        iwm_history_data = iwm_history_data2['data']

        spy_history_file = main_media_url+f'/media/upload_file/investing/json/spy_strategy_history.json'
        spy_f2 = open(spy_history_file)
        spy_history_data2 = json.load(spy_f2)
        spy_history_data = spy_history_data2['data']

        qqq_history_file = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_history.json'
        qqq_f2 = open(qqq_history_file)
        qqq_history_data2 = json.load(qqq_f2)
        qqq_history_data = qqq_history_data2['data']

        history_data={
            'stock_history_data': stock_history_data,
            'spx_history_data': spx_history_data,
            'iwm_history_data': iwm_history_data,
            'spy_history_data': spy_history_data,
            'qqq_history_data': qqq_history_data
        }
        all_history_data={}
        all_history_data_file = main_media_url+f'/media/upload_file/investing/json/all_strategy_history.json'
        with open(all_history_data_file, 'w', encoding='utf-8') as all_history_data_file1:
            all_history_data["data"]=history_data
            json.dump(all_history_data, all_history_data_file1, indent=4)    
        return True             
    except Exception as error:
        return False


def IWMStrategyDeleteDataCurrentAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []


def SPYStrategyGroupNameAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def SPYStrategyDeleteDataAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def SPYStrategyGroupNameTranAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def SPYStrategyDeleteDataTranAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def SPYStrategyGroupNameCurrentAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []

def spy_history_data_func():
    fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy.json'
    f = open(fileName)
    data = json.load(f)
    array_data = data['data']
    compareData1 = generate_hierarchy_rows_spy(array_data, 'i')
    fileName2 = main_media_url+f'/media/upload_file/investing/json/spy_strategy_tran.json'
    f2 = open(fileName2)
    data2 = json.load(f2)
    array_data2 = data2['data']
    compareData2 = generate_hierarchy_rows_spy(array_data2, 't')
    fileName3 = main_media_url+f'/media/upload_file/investing/json/spy_strategy_current.json'
    f3 = open(fileName3)
    data3 = json.load(f3)
    array_data3 = data3['data']  
    CurrentDataPointValue = 0
    merge_data_summary_data1, as_of_now_total_return_sum_price, spy_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_spy(compareData1, compareData2, array_data3)
    summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_spy(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)
        
    spy_history_file = main_media_url+f'/media/upload_file/investing/json/spy_strategy_history.json'
    spy_f2 = open(spy_history_file)
    spy_history_data2 = json.load(spy_f2)
    spy_history_data = spy_history_data2['data']
    spy_history_data.append(history_section)
    history_file_data2={}
    with open(spy_history_file, 'w', encoding='utf-8') as histroy_file2:
        history_file_data2["data"]=spy_history_data
        json.dump(history_file_data2, histroy_file2, indent=4)

def SPYStrategyGroupNameHistoryAPIFunction(group_name):
    try:
        # history data save start
        spy_history_data_func()
        
        # history data save end

        fileName1 = main_media_url+f'/media/upload_file/investing/json/spy_strategy.json'
        f1 = open(fileName1)
        data1 = json.load(f1)
        array_data1 = data1['data']
        compareData1 = [x for x in array_data1 if x['group'] != group_name ]
        file_data1={}
        with open(fileName1, 'w', encoding='utf-8') as file1:
            file_data1["data"]=compareData1
            json.dump(file_data1, file1, indent=4)
        fileName2 = main_media_url+f'/media/upload_file/investing/json/spy_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = [x for x in array_data2 if x['group'] != group_name ]
        file_data2={}
        with open(fileName2, 'w', encoding='utf-8') as file2:
            file_data2["data"]=compareData2
            json.dump(file_data2, file2, indent=4)
        fileName3 = main_media_url+f'/media/upload_file/investing/json/spy_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']
        # compareData3 = [x for x in array_data3 if x['group'] != group_name ]
        file_data3={}
        with open(fileName3, 'w', encoding='utf-8') as file3:
            # file_data3["data"]=compareData3
            file_data3["data"]=[]
            json.dump(file_data3, file3, indent=4)

        stock_history_file = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_history.json'
        stock_f2 = open(stock_history_file)
        stock_history_data2 = json.load(stock_f2)
        stock_history_data = stock_history_data2['data']
        spx_history_file = main_media_url+f'/media/upload_file/investing/json/spx_strategy_history.json'
        spx_f2 = open(spx_history_file)
        spx_history_data2 = json.load(spx_f2)
        spx_history_data = spx_history_data2['data']
        iwm_history_file = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_history.json'
        iwm_f2 = open(iwm_history_file)
        iwm_history_data2 = json.load(iwm_f2)
        iwm_history_data = iwm_history_data2['data']
        spy_history_file = main_media_url+f'/media/upload_file/investing/json/spy_strategy_history.json'
        spy_f2 = open(spy_history_file)
        spy_history_data2 = json.load(spy_f2)
        spy_history_data = spy_history_data2['data']

        qqq_history_file = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_history.json'
        qqq_f2 = open(qqq_history_file)
        qqq_history_data2 = json.load(qqq_f2)
        qqq_history_data = qqq_history_data2['data']
        history_data={
            'stock_history_data': stock_history_data,
            'spx_history_data': spx_history_data,
            'iwm_history_data': iwm_history_data,
            'spy_history_data': spy_history_data,
            'qqq_history_data': qqq_history_data
        }
        all_history_data={}
        all_history_data_file = main_media_url+f'/media/upload_file/investing/json/all_strategy_history.json'
        with open(all_history_data_file, 'w', encoding='utf-8') as all_history_data_file1:
            all_history_data["data"]=history_data
            json.dump(all_history_data, all_history_data_file1, indent=4) 
        return True             
    except Exception as error:
        return False


def SPYStrategyDeleteDataCurrentAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []


def QQQStrategyGroupNameAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def QQQStrategyDeleteDataAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def QQQStrategyGroupNameTranAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def QQQStrategyDeleteDataTranAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def QQQStrategyGroupNameCurrentAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []

def qqq_history_data_func():
    fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy.json'
    f = open(fileName)
    data = json.load(f)
    array_data = data['data']
    compareData1 = generate_hierarchy_rows_qqq(array_data, 'i')
    fileName2 = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_tran.json'
    f2 = open(fileName2)
    data2 = json.load(f2)
    array_data2 = data2['data']
    compareData2 = generate_hierarchy_rows_qqq(array_data2, 't')
    fileName3 = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_current.json'
    f3 = open(fileName3)
    data3 = json.load(f3)
    array_data3 = data3['data']  
    CurrentDataPointValue = 0
    merge_data_summary_data1, as_of_now_total_return_sum_price, qqq_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_qqq(compareData1, compareData2, array_data3)
    summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_qqq(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)
        
    qqq_history_file = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_history.json'
    qqq_f2 = open(qqq_history_file)
    qqq_history_data2 = json.load(qqq_f2)
    qqq_history_data = qqq_history_data2['data']
    qqq_history_data.append(history_section)
    history_file_data2={}
    with open(qqq_history_file, 'w', encoding='utf-8') as histroy_file2:
        history_file_data2["data"]=qqq_history_data
        json.dump(history_file_data2, histroy_file2, indent=4)

def QQQStrategyGroupNameHistoryAPIFunction(group_name):
    try:
        # history data save start
        qqq_history_data_func()
        
        # history data save end

        fileName1 = main_media_url+f'/media/upload_file/investing/json/qqq_strategy.json'
        f1 = open(fileName1)
        data1 = json.load(f1)
        array_data1 = data1['data']
        compareData1 = [x for x in array_data1 if x['group'] != group_name ]
        file_data1={}
        with open(fileName1, 'w', encoding='utf-8') as file1:
            file_data1["data"]=compareData1
            json.dump(file_data1, file1, indent=4)

        fileName2 = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = [x for x in array_data2 if x['group'] != group_name ]
        file_data2={}
        with open(fileName2, 'w', encoding='utf-8') as file2:
            file_data2["data"]=compareData2
            json.dump(file_data2, file2, indent=4)

        fileName3 = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']
        # compareData3 = [x for x in array_data3 if x['group'] != group_name ]
        file_data3={}
        with open(fileName3, 'w', encoding='utf-8') as file3:
            # file_data3["data"]=compareData3
            file_data3["data"]=[]
            json.dump(file_data3, file3, indent=4)

        stock_history_file = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_history.json'
        stock_f2 = open(stock_history_file)
        stock_history_data2 = json.load(stock_f2)
        stock_history_data = stock_history_data2['data']

        spx_history_file = main_media_url+f'/media/upload_file/investing/json/spx_strategy_history.json'
        spx_f2 = open(spx_history_file)
        spx_history_data2 = json.load(spx_f2)
        spx_history_data = spx_history_data2['data']

        iwm_history_file = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_history.json'
        iwm_f2 = open(iwm_history_file)
        iwm_history_data2 = json.load(iwm_f2)
        iwm_history_data = iwm_history_data2['data']

        spy_history_file = main_media_url+f'/media/upload_file/investing/json/spy_strategy_history.json'
        spy_f2 = open(spy_history_file)
        spy_history_data2 = json.load(spy_f2)
        spy_history_data = spy_history_data2['data']

        qqq_history_file = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_history.json'
        qqq_f2 = open(qqq_history_file)
        qqq_history_data2 = json.load(qqq_f2)
        qqq_history_data = qqq_history_data2['data']

        history_data={
            'stock_history_data': stock_history_data,
            'spx_history_data': spx_history_data,
            'iwm_history_data': iwm_history_data,
            'spy_history_data': spy_history_data,
            'qqq_history_data': qqq_history_data
        }
        all_history_data={}
        all_history_data_file = main_media_url+f'/media/upload_file/investing/json/all_strategy_history.json'
        with open(all_history_data_file, 'w', encoding='utf-8') as all_history_data_file1:
            all_history_data["data"]=history_data
            json.dump(all_history_data, all_history_data_file1, indent=4)    
        return True             
    except Exception as error:
        return False


def QQQStrategyDeleteDataCurrentAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def XSPStrategyGroupNameAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/xsp_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def XSPStrategyDeleteDataAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/xsp_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def XSPStrategyGroupNameTranAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []


def XSPStrategyDeleteDataTranAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4252 array_data", array_data)
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def XSPStrategyGroupNameCurrentAPIFunction(group_name):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = [x for x in array_data if x['group'] == group_name ]
        return compareData              
    except Exception as error:
        return []

def xsp_history_data_func():
    fileName = main_media_url+f'/media/upload_file/investing/json/xsp_strategy.json'
    f = open(fileName)
    data = json.load(f)
    array_data = data['data']
    compareData1 = generate_hierarchy_rows_xsp(array_data, 'i')
    fileName2 = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_tran.json'
    f2 = open(fileName2)
    data2 = json.load(f2)
    array_data2 = data2['data']
    compareData2 = generate_hierarchy_rows_xsp(array_data2, 't')
    fileName3 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_current.json'
    f3 = open(fileName3)
    data3 = json.load(f3)
    array_data3 = data3['data']  
    CurrentDataPointValue = 0
    merge_data_summary_data1, as_of_now_total_return_sum_price, xsp_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_xsp(compareData1, compareData2, array_data3)
    summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_xsp(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)
        
    xsp_history_file = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_history.json'
    xsp_f2 = open(xsp_history_file)
    xsp_history_data2 = json.load(xsp_f2)
    xsp_history_data = xsp_history_data2['data']
    xsp_history_data.append(history_section)
    history_file_data2={}
    with open(xsp_history_file, 'w', encoding='utf-8') as histroy_file2:
        history_file_data2["data"]=xsp_history_data
        json.dump(history_file_data2, histroy_file2, indent=4)

def XSPStrategyGroupNameHistoryAPIFunction(group_name):
    try:
        # history data save start
        xsp_history_data_func()
        
        # history data save end

        fileName1 = main_media_url+f'/media/upload_file/investing/json/xsp_strategy.json'
        f1 = open(fileName1)
        data1 = json.load(f1)
        array_data1 = data1['data']
        compareData1 = [x for x in array_data1 if x['group'] != group_name ]
        file_data1={}
        with open(fileName1, 'w', encoding='utf-8') as file1:
            file_data1["data"]=compareData1
            json.dump(file_data1, file1, indent=4)

        fileName2 = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = [x for x in array_data2 if x['group'] != group_name ]
        file_data2={}
        with open(fileName2, 'w', encoding='utf-8') as file2:
            file_data2["data"]=compareData2
            json.dump(file_data2, file2, indent=4)

        fileName3 = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']
        compareData3 = [x for x in array_data3 if x['group'] != group_name ]
        file_data3={}
        with open(fileName3, 'w', encoding='utf-8') as file3:
            file_data3["data"]=compareData3
            json.dump(file_data3, file3, indent=4)

        stock_history_file = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_history.json'
        stock_f2 = open(stock_history_file)
        stock_history_data2 = json.load(stock_f2)
        stock_history_data = stock_history_data2['data']

        spx_history_file = main_media_url+f'/media/upload_file/investing/json/spx_strategy_history.json'
        spx_f2 = open(spx_history_file)
        spx_history_data2 = json.load(spx_f2)
        spx_history_data = spx_history_data2['data']

        iwm_history_file = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_history.json'
        iwm_f2 = open(iwm_history_file)
        iwm_history_data2 = json.load(iwm_f2)
        iwm_history_data = iwm_history_data2['data']

        xsp_history_file = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_history.json'
        xsp_f2 = open(xsp_history_file)
        xsp_history_data2 = json.load(xsp_f2)
        xsp_history_data = xsp_history_data2['data']

        history_data={
            'stock_history_data': stock_history_data,
            'spx_history_data': spx_history_data,
            'iwm_history_data': iwm_history_data,
            'xsp_history_data': xsp_history_data
        }
        all_history_data={}
        all_history_data_file = main_media_url+f'/media/upload_file/investing/json/all_strategy_history.json'
        with open(all_history_data_file, 'w', encoding='utf-8') as all_history_data_file1:
            all_history_data["data"]=history_data
            json.dump(all_history_data, all_history_data_file1, indent=4)    
        return True             
    except Exception as error:
        return False


def XSPStrategyDeleteDataCurrentAPIFunction(index, group_name, side_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/xsp_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        for group in array_data:
            if group.get("group") == group_name and side_data == "left_data":
                left_data = group.get(side_data, [])
                if 0 <= index < len(left_data):
                    del left_data[index]
                # return array_data
            if group.get("group") == group_name and side_data == "right_data":
                right_data = group.get(side_data, [])
                if 0 <= index < len(right_data):
                    del right_data[index]
        # print("4278 array_data", array_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=array_data
            json.dump(file_data, file, indent=4)
        compareData = [x for x in array_data if x['group'] == group_name ]
        # print("4254 compareData", compareData)
        return compareData              
    except Exception as error:
        return []


def generate_hierarchy_rows(data, data_source_name):
    rows = []
    row_id = 0

    def empty_row(hierarchy):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": "",
            "sym_id": "",
            "strike_point": "",
            "side": "",
            "price": "",
            "c_strike": "",
            "exp_date": "",
            "V_gap": "",
            "H_gap": "",
        })
        row_id += 1

    def data_row(hierarchy, item):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": item.get("group_id", ""),
            "sym_id": item.get("sym_id", ""),
            "strike_point": item.get("strike_point", ""),
            "side": item.get("side", ""),
            "price": item.get("price", ""),
            "c_strike": item.get("c_strike", ""),
            "exp_date": item.get("exp_date", ""),
            "V_gap": item.get("V_gap", ""),
            "H_gap": item.get("H_gap", ""),
        })
        row_id += 1

    for group_index, group in enumerate(data, start=1):
        # print("4326 group_index, group", group_index, group)
        # group_name = f"Group{group_index}"
        group_name = group['group']
        # print("4328 group_name", group_name)
        # Group root
        empty_row([group_name])

        # Left Data
        empty_row([group_name, "Left Data"])
        for i, item in enumerate(group.get("left_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Left Data", index_number], item)

        # Right Data
        empty_row([group_name, "Right Data"])
        for i, item in enumerate(group.get("right_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Right Data", index_number], item)

    return rows


def generate_hierarchy_rows_spx(data, data_source_name):
    rows = []
    row_id = 0

    def empty_row(hierarchy):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": "",
            "strike_point": "",
            "side": "",
            "price": "",
            "exp_date": "",
        })
        row_id += 1

    def data_row(hierarchy, item):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": item.get("group_id", ""),
            "strike_point": item.get("strike_point", ""),
            "side": item.get("side", ""),
            "price": item.get("price", ""),
            "exp_date": item.get("exp_date", ""),
        })
        row_id += 1

    for group_index, group in enumerate(data, start=1):
        group_name = group['group']
        # Group root
        empty_row([group_name])

        # Left Data
        empty_row([group_name, "Left Data"])
        for i, item in enumerate(group.get("left_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Left Data", index_number], item)

        # Right Data
        empty_row([group_name, "Right Data"])
        for i, item in enumerate(group.get("right_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Right Data", index_number], item)

    return rows


def generate_hierarchy_rows_iwm(data, data_source_name):
    rows = []
    row_id = 0

    def empty_row(hierarchy):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": "",
            "strike_point": "",
            "side": "",
            "price": "",
            "exp_date": "",
        })
        row_id += 1

    def data_row(hierarchy, item):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": item.get("group_id", ""),
            "strike_point": item.get("strike_point", ""),
            "side": item.get("side", ""),
            "price": item.get("price", ""),
            "exp_date": item.get("exp_date", ""),
        })
        row_id += 1

    for group_index, group in enumerate(data, start=1):
        group_name = group['group']
        # Group root
        empty_row([group_name])

        # Left Data
        empty_row([group_name, "Left Data"])
        for i, item in enumerate(group.get("left_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Left Data", index_number], item)

        # Right Data
        empty_row([group_name, "Right Data"])
        for i, item in enumerate(group.get("right_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Right Data", index_number], item)

    return rows

def generate_hierarchy_rows_spy(data, data_source_name):
    rows = []
    row_id = 0

    def empty_row(hierarchy):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": "",
            "strike_point": "",
            "side": "",
            "price": "",
            "exp_date": "",
        })
        row_id += 1

    def data_row(hierarchy, item):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": item.get("group_id", ""),
            "strike_point": item.get("strike_point", ""),
            "side": item.get("side", ""),
            "price": item.get("price", ""),
            "exp_date": item.get("exp_date", ""),
        })
        row_id += 1

    for group_index, group in enumerate(data, start=1):
        group_name = group['group']
        # Group root
        empty_row([group_name])

        # Left Data
        empty_row([group_name, "Left Data"])
        for i, item in enumerate(group.get("left_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Left Data", index_number], item)

        # Right Data
        empty_row([group_name, "Right Data"])
        for i, item in enumerate(group.get("right_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Right Data", index_number], item)

    return rows


def generate_hierarchy_rows_qqq(data, data_source_name):
    rows = []
    row_id = 0

    def empty_row(hierarchy):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": "",
            "strike_point": "",
            "side": "",
            "price": "",
            "exp_date": "",
        })
        row_id += 1

    def data_row(hierarchy, item):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": item.get("group_id", ""),
            "strike_point": item.get("strike_point", ""),
            "side": item.get("side", ""),
            "price": item.get("price", ""),
            "exp_date": item.get("exp_date", ""),
        })
        row_id += 1

    for group_index, group in enumerate(data, start=1):
        group_name = group['group']
        # Group root
        empty_row([group_name])

        # Left Data
        empty_row([group_name, "Left Data"])
        for i, item in enumerate(group.get("left_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Left Data", index_number], item)

        # Right Data
        empty_row([group_name, "Right Data"])
        for i, item in enumerate(group.get("right_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Right Data", index_number], item)

    return rows

def generate_hierarchy_rows_xsp(data, data_source_name):
    rows = []
    row_id = 0

    def empty_row(hierarchy):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": "",
            "strike_point": "",
            "side": "",
            "price": "",
            "exp_date": "",
        })
        row_id += 1

    def data_row(hierarchy, item):
        nonlocal row_id
        rows.append({
            "id": row_id,
            "hierarchy": hierarchy,
            "group_id": item.get("group_id", ""),
            "strike_point": item.get("strike_point", ""),
            "side": item.get("side", ""),
            "price": item.get("price", ""),
            "exp_date": item.get("exp_date", ""),
        })
        row_id += 1

    for group_index, group in enumerate(data, start=1):
        group_name = group['group']
        # Group root
        empty_row([group_name])

        # Left Data
        empty_row([group_name, "Left Data"])
        for i, item in enumerate(group.get("left_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Left Data", index_number], item)

        # Right Data
        empty_row([group_name, "Right Data"])
        for i, item in enumerate(group.get("right_data", [])):
            index_number = f'{data_source_name}{str(i)}'
            data_row([group_name, "Right Data", index_number], item)

    return rows


def merge_by_hierarchy(list1, list2):
    merged = {}
    
    to_delete_list1 = set()
    to_delete_list2 = set()
    as_of_now_total_return_sum_price=0

    for i_idx, i1 in enumerate(list1):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                i1['sym_id'] == j1['sym_id'] and
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                to_delete_list1.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)
    
    #with in transaction
    for i_idx, i1 in enumerate(list2):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                i1['sym_id'] == j1['sym_id'] and
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                to_delete_list2.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)

    # Delete safely (reverse order)
    list1 = [item for idx, item in enumerate(list1) if idx not in to_delete_list1]
    list2 = [item for idx, item in enumerate(list2) if idx not in to_delete_list2]

    # process both lists
    for item in list1 + list2:
        key = tuple(item["hierarchy"])
        
        if key not in merged:
            merged[key] = item.copy()
    
    # re-generate serial IDs
    result = []
    for new_id, item in enumerate(merged.values()):
        item["id"] = new_id
        result.append(item)
    
    return result, as_of_now_total_return_sum_price

def RelizeProfit(list1, list2):
    sub_list = list1 + list2
    # print("4772 sub_list", sub_list)
    all_list = []
    left_realize = []
    right_list = []
    strike_point_list = []
    for index, item in enumerate(sub_list):
        if len(item['hierarchy']) == 3:
            strike_point_list.append(str(item['strike_point']))
            section={}
            section['strike_point'] = str(item['strike_point'])
            section['side'] = str(item['side'])
            section['price'] = str(item['price'])
            all_list.append(section)
    # print("4780 strike_point_list", strike_point_list)   
    unique_strike_point_list= list(set(strike_point_list))         
    # print("4782 unique_strike_point_list", unique_strike_point_list) 
    # print("4788 all_list", all_list) 
    result_positive=[]
    result_negative=[]
    for ui in unique_strike_point_list:
        result_positive += [d for d in all_list if d['strike_point'] == ui and d['side']=='1']
        result_negative += [d for d in all_list if d['strike_point'] == ui and d['side']=='-1']
    # print("4792 result_positive", result_positive)
    # print("4793 result_negative", result_negative)
    sum_of_return = 0 
    for rp in result_positive:
        for rn in result_negative:
            if rp['strike_point'] == rn['strike_point'] and rp['side'] == '1' and rn['side'] == '-1':
                sum_of_return = round(float(sum_of_return)+(float(rp['price'])*float(rp['side']))+(float(rn['price'])*float(rn['side'])), 2)
                result_negative.remove(rn)
                break
    # print("sum_of_return", sum_of_return)
    return sum_of_return
      
        

def merge_by_hierarchy_spx(list1, list2, list3):
    merged = {}
    to_delete_list1 = set()
    to_delete_list2 = set()
    as_of_now_total_return_sum_price=0
    short_term_sum = 0
    long_term_sum = 0
    left_side_minus_count = 0
    left_side_plus_count = 0
    right_side_minus_count = 0
    right_side_plus_count = 0
    #with in intitial to transaction

    result_return_sum = RelizeProfit(list1, list2)
    # print("4788 result_return_sum", result_return_sum)
    
    for i_idx, i1 in enumerate(list1):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                # print("4816")
                to_delete_list1.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)
    

    #with in transaction
    for i_idx, i1 in enumerate(list2):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                to_delete_list2.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)

    # Delete safely (reverse order)
    list1 = [item for idx, item in enumerate(list1) if idx not in to_delete_list1]
    list2 = [item for idx, item in enumerate(list2) if idx not in to_delete_list2]
    # process both lists
    for item in list1 + list2:
        key = tuple(item["hierarchy"])
        
        if key not in merged:
            merged[key] = item.copy()
    
    # re-generate serial IDs
    result = []
    left_point_list = []
    left_point_list_f = []
    left_point_list_t = []
    left_point_list_t_f = []
    left_point_list_all = []
    left_point_list_all_f = []
    right_point_list = []
    right_point_list_f = []
    right_point_list_t = []
    right_point_list_t_f = []
    right_point_list_all = []
    right_point_list_all_f = []
    for new_id, item in enumerate(merged.values()):
        item["id"] = new_id
        result.append(item)
        if len(item['hierarchy']) == 3:
            if item['hierarchy'][1]  in ('Left Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4882 current_date", current_date)
                # print("4883 expiry_date", expiry_date)
                if current_date == expiry_date:
                    left_point_list_all.append(item)
                    left_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    left_point_list_all_f.append(item)
                    left_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    left_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    left_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    left_side_minus_count+=1
                else:
                    left_side_plus_count+=1
            if item['hierarchy'][1]  in ('Right Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4895 current_date", current_date)
                # print("4896 expiry_date", expiry_date)
                if current_date == expiry_date:
                    right_point_list_all.append(item)
                    right_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    right_point_list_all_f.append(item)
                    right_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    right_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    right_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    right_side_minus_count+=1
                else:
                    right_side_plus_count+=1

            if int(item["side"]) == -1:
                short_term_sum = round(short_term_sum+(float(item["side"]) * float(item["price"])), 2)
            else:
                long_term_sum = round(long_term_sum+(float(item["side"]) * float(item["price"])), 2)
    
    # print("4910 left_point_list_t", left_point_list_t)
    # print("4911 right_point_list_t", right_point_list_t)
    # print("4912 left_point_list_all", left_point_list_all)
    left_point_list_min = min(left_point_list_t, default=None)
    right_point_list_min = min(right_point_list_t, default=None)
    left_point_list_min_f = min(left_point_list_t_f, default=None)
    right_point_list_min_f = min(right_point_list_t_f, default=None)
    total_point_list = left_point_list + right_point_list
    left_point_start = 0
    left_point_end = 0
    right_point_start = 0
    right_point_end = 0
    left_point_start_f = 0
    left_point_end_f = 0
    right_point_start_f = 0
    right_point_end_f = 0
    if left_point_list_min is not None:
        left_point_start = left_point_list_min - 150
        left_point_end = left_point_list_min + 150
    if right_point_list_min is not None:
        right_point_start = right_point_list_min - 150
        right_point_end = right_point_list_min + 150
    if left_point_list_min_f is not None:
        left_point_start_f = left_point_list_min_f - 150
        left_point_end_f = left_point_list_min_f + 150
    if right_point_list_min_f is not None:
        right_point_start_f = right_point_list_min_f - 150
        right_point_end_f = right_point_list_min_f + 150

    left_data = []
    right_data = []
    left_data_f = []
    right_data_f = []
    # print("4887")
    for i in range(left_point_start, left_point_end, 5):
        left_data.append(i)
    for i in range(right_point_start, right_point_end, 5):
        right_data.append(i)
    for i in range(left_point_start_f, left_point_end_f, 5):
        left_data_f.append(i)
    for i in range(right_point_start_f, right_point_end_f, 5):
        right_data_f.append(i)
    # print("4891 left_data", left_data)    
    # print("4892 right_data", right_data)  
    # print("4918 left_side_minus_count, left_side_plus_count", left_side_minus_count, left_side_plus_count)  
    # print("4919 right_side_minus_count, right_side_plus_count", right_side_minus_count, right_side_plus_count)  
    # print("4921 total_point_list", total_point_list) 
    # print("4922 left_data", left_data)  
    # print("4922 left_point_list_all", left_point_list_all)
    minus_left_point_list = []
    minus_right_point_list = []
    left_side_strike_point_minus = []
    left_side_strike_point_plus = []
    right_side_strike_point_minus = []
    right_side_strike_point_plus = []
    left_side_price_sum = 0
    for ld in left_data:
        for lpla in left_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = left_point_list.count(int(lpla['strike_point']))
                minus_left_point_list.append(int(lpla['strike_point']))
                left_side_price_sum = round(left_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                left_side_strike_point_minus.append(int(lpla['strike_point']))
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                left_side_strike_point_plus.append(int(lpla['strike_point']))

    max_left_span = int(min(left_point_list, default=0) + (left_side_price_sum/2))
    left_side_strike_point_margin = 0
    try:
        left_side_strike_point_margin = abs(((sum(left_side_strike_point_plus) / len(left_side_strike_point_plus))-(sum(left_side_strike_point_minus) / len(left_side_strike_point_minus)))*100)
    except:
        left_side_strike_point_margin = 0
    right_side_price_sum = 0
    for ld in right_data:
        for lpla in right_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_minus.append(int(lpla['strike_point']))

            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_plus.append(int(lpla['strike_point']))

    max_right_span = int(max(right_point_list, default=0) - (right_side_price_sum/2))
    gap_or_overlap = (int(min(right_point_list, default=0) + (right_side_price_sum/2) - int(max(left_point_list, default=0) - (left_side_price_sum/2))))
    gap_or_overlap_text = f'{gap_or_overlap} ({int(max(left_point_list, default=0) - (left_side_price_sum/2))}, {int(min(right_point_list, default=0) + (right_side_price_sum/2))})'
    right_side_strike_point_margin = 0
    try:
        right_side_strike_point_margin = abs(((sum(right_side_strike_point_plus) / len(right_side_strike_point_plus))-(sum(right_side_strike_point_minus) / len(right_side_strike_point_minus)))*100)
    except:
        right_side_strike_point_margin = 0 

    if len(list3) !=0:
        left_point_list.append(int(list3[0]['strike_point']))
        right_point_list.append(int(list3[0]['strike_point']))

    left_gap_alert = 0
    left_span_alert = 0
    if len(list3) !=0:
        left_gap_alert = int((abs(max(minus_left_point_list, default=0) - abs(left_side_price_sum/2)))-(int(list3[0]['strike_point'])))
        left_span_alert = int((max_left_span) - int(list3[0]['strike_point']))
    right_gap_alert = 0
    right_span_alert = 0
    if len(list3) !=0:
        right_gap_alert = int((int(list3[0]['strike_point']) - (abs(min(minus_right_point_list, default=0) - abs(right_side_price_sum/2)))))
        right_span_alert = int(int(list3[0]['strike_point']) - max_right_span)

    spx_chart_count = {
        "short_term_sum": short_term_sum,
        "long_term_sum": long_term_sum,
        "left_side_minus_count": left_side_minus_count,
        "left_side_plus_count": left_side_plus_count,
        "right_side_minus_count": right_side_minus_count,
        "right_side_plus_count": right_side_plus_count,
        'max_left_span': max_left_span,
        'max_right_span': max_right_span,
        'gap_or_overlap': gap_or_overlap,
        'gap_or_overlap_text': gap_or_overlap_text,
        'left_gap_alert': left_gap_alert,
        'right_gap_alert': right_gap_alert,
        'left_span_alert': left_span_alert,
        'right_span_alert': right_span_alert,
        'left_side_strike_point_margin': left_side_strike_point_margin,
        'right_side_strike_point_margin': right_side_strike_point_margin,
        'return_value': result_return_sum,
    }
    spx_chart_data = {
        'left_data': left_data,
        'right_data': right_data,
        'left_data_f': left_data_f,
        'right_data_f': right_data_f,
        'left_point_list': left_point_list,
        'right_point_list': right_point_list,
        'left_point_list_f': left_point_list_f,
        'right_point_list_f': right_point_list_f,
        'left_point_list_all': left_point_list_all,
        'right_point_list_all': right_point_list_all,
        'left_point_list_all_f': left_point_list_all_f,
        'right_point_list_all_f': right_point_list_all_f,
        'spx_chart_count': spx_chart_count,
        'total_point_list': total_point_list,
    }
    return result, result_return_sum, spx_chart_data, short_term_sum, long_term_sum
    # return result, as_of_now_total_return_sum_price, spx_chart_data, short_term_sum, long_term_sum

def merge_by_hierarchy_iwm(list1, list2, list3):
    merged = {}
    to_delete_list1 = set()
    to_delete_list2 = set()
    as_of_now_total_return_sum_price=0
    short_term_sum = 0
    long_term_sum = 0
    left_side_minus_count = 0
    left_side_plus_count = 0
    right_side_minus_count = 0
    right_side_plus_count = 0
    #with in intitial to transaction

    result_return_sum = RelizeProfit(list1, list2)
    # print("4788 result_return_sum", result_return_sum)
    
    for i_idx, i1 in enumerate(list1):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                # print("4816")
                to_delete_list1.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)
    

    #with in transaction
    for i_idx, i1 in enumerate(list2):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                to_delete_list2.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)

    # Delete safely (reverse order)
    list1 = [item for idx, item in enumerate(list1) if idx not in to_delete_list1]
    list2 = [item for idx, item in enumerate(list2) if idx not in to_delete_list2]
    # process both lists
    for item in list1 + list2:
        key = tuple(item["hierarchy"])
        
        if key not in merged:
            merged[key] = item.copy()
    
    # re-generate serial IDs
    result = []
    left_point_list = []
    left_point_list_f = []
    left_point_list_t = []
    left_point_list_t_f = []
    left_point_list_all = []
    left_point_list_all_f = []
    right_point_list = []
    right_point_list_f = []
    right_point_list_t = []
    right_point_list_t_f = []
    right_point_list_all = []
    right_point_list_all_f = []
    for new_id, item in enumerate(merged.values()):
        item["id"] = new_id
        result.append(item)
        if len(item['hierarchy']) == 3:
            if item['hierarchy'][1]  in ('Left Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4882 current_date", current_date)
                # print("4883 expiry_date", expiry_date)
                if current_date == expiry_date:
                    left_point_list_all.append(item)
                    left_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    left_point_list_all_f.append(item)
                    left_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    left_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    left_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    left_side_minus_count+=1
                else:
                    left_side_plus_count+=1
            if item['hierarchy'][1]  in ('Right Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4895 current_date", current_date)
                # print("4896 expiry_date", expiry_date)
                if current_date == expiry_date:
                    right_point_list_all.append(item)
                    right_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    right_point_list_all_f.append(item)
                    right_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    right_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    right_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    right_side_minus_count+=1
                else:
                    right_side_plus_count+=1

            if int(item["side"]) == -1:
                short_term_sum = round(short_term_sum+(float(item["side"]) * float(item["price"])), 2)
            else:
                long_term_sum = round(long_term_sum+(float(item["side"]) * float(item["price"])), 2)
    
    # print("4910 left_point_list_t", left_point_list_t)
    # print("4911 right_point_list_t", right_point_list_t)
    # print("4912 left_point_list_all", left_point_list_all)
    left_point_list_min = min(left_point_list_t, default=None)
    right_point_list_min = min(right_point_list_t, default=None)
    left_point_list_min_f = min(left_point_list_t_f, default=None)
    right_point_list_min_f = min(right_point_list_t_f, default=None)
    total_point_list = left_point_list + right_point_list
    left_point_start = 0
    left_point_end = 0
    right_point_start = 0
    right_point_end = 0
    left_point_start_f = 0
    left_point_end_f = 0
    right_point_start_f = 0
    right_point_end_f = 0
    if left_point_list_min is not None:
        left_point_start = left_point_list_min - 30
        left_point_end = left_point_list_min + 30
    if right_point_list_min is not None:
        right_point_start = right_point_list_min - 30
        right_point_end = right_point_list_min + 30
    if left_point_list_min_f is not None:
        left_point_start_f = left_point_list_min_f - 30
        left_point_end_f = left_point_list_min_f + 30
    if right_point_list_min_f is not None:
        right_point_start_f = right_point_list_min_f - 30
        right_point_end_f = right_point_list_min_f + 30

    left_data = []
    right_data = []
    left_data_f = []
    right_data_f = []
    # print("4887")
    for i in range(left_point_start, left_point_end, 1):
        left_data.append(i)
    for i in range(right_point_start, right_point_end, 1):
        right_data.append(i)
    for i in range(left_point_start_f, left_point_end_f, 1):
        left_data_f.append(i)
    for i in range(right_point_start_f, right_point_end_f, 1):
        right_data_f.append(i)
    # print("4891 left_data", left_data)    
    # print("4892 right_data", right_data)  
    # print("4918 left_side_minus_count, left_side_plus_count", left_side_minus_count, left_side_plus_count)  
    # print("4919 right_side_minus_count, right_side_plus_count", right_side_minus_count, right_side_plus_count)  
    # print("4921 total_point_list", total_point_list) 
    # print("4922 left_data", left_data)  
    # print("4922 left_point_list_all", left_point_list_all)
    minus_left_point_list = []
    minus_right_point_list = []
    left_side_strike_point_minus = []
    left_side_strike_point_plus = []
    right_side_strike_point_minus = []
    right_side_strike_point_plus = []
    left_side_price_sum = 0
    for ld in left_data:
        for lpla in left_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = left_point_list.count(int(lpla['strike_point']))
                minus_left_point_list.append(int(lpla['strike_point']))
                left_side_price_sum = round(left_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                left_side_strike_point_minus.append(int(lpla['strike_point']))
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                left_side_strike_point_plus.append(int(lpla['strike_point']))

    max_left_span = int(min(left_point_list, default=0) + (left_side_price_sum/2))
    left_side_strike_point_margin = 0
    try:
        left_side_strike_point_margin = abs(((sum(left_side_strike_point_plus) / len(left_side_strike_point_plus))-(sum(left_side_strike_point_minus) / len(left_side_strike_point_minus)))*100)
    except:
        left_side_strike_point_margin = 0
    right_side_price_sum = 0
    for ld in right_data:
        for lpla in right_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_minus.append(int(lpla['strike_point']))

            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_plus.append(int(lpla['strike_point']))

    max_right_span = int(max(right_point_list, default=0) - (right_side_price_sum/2))
    gap_or_overlap = (int(min(right_point_list, default=0) + (right_side_price_sum/2) - int(max(left_point_list, default=0) - (left_side_price_sum/2))))
    gap_or_overlap_text = f'{gap_or_overlap} ({int(max(left_point_list, default=0) - (left_side_price_sum/2))}, {int(min(right_point_list, default=0) + (right_side_price_sum/2))})'
    right_side_strike_point_margin = 0
    try:
        right_side_strike_point_margin = abs(((sum(right_side_strike_point_plus) / len(right_side_strike_point_plus))-(sum(right_side_strike_point_minus) / len(right_side_strike_point_minus)))*100)
    except:
        right_side_strike_point_margin = 0 

    if len(list3) !=0:
        left_point_list.append(int(list3[0]['strike_point']))
        right_point_list.append(int(list3[0]['strike_point']))

    left_gap_alert = 0
    left_span_alert = 0
    if len(list3) !=0:
        left_gap_alert = int((abs(max(minus_left_point_list, default=0) - abs(left_side_price_sum/2)))-(int(list3[0]['strike_point'])))
        left_span_alert = int((max_left_span) - int(list3[0]['strike_point']))
    right_gap_alert = 0
    right_span_alert = 0
    if len(list3) !=0:
        right_gap_alert = int((int(list3[0]['strike_point']) - (abs(min(minus_right_point_list, default=0) - abs(right_side_price_sum/2)))))
        right_span_alert = int(int(list3[0]['strike_point']) - max_right_span)

    iwm_chart_count = {
        "short_term_sum": short_term_sum,
        "long_term_sum": long_term_sum,
        "left_side_minus_count": left_side_minus_count,
        "left_side_plus_count": left_side_plus_count,
        "right_side_minus_count": right_side_minus_count,
        "right_side_plus_count": right_side_plus_count,
        'max_left_span': max_left_span,
        'max_right_span': max_right_span,
        'gap_or_overlap': gap_or_overlap,
        'gap_or_overlap_text': gap_or_overlap_text,
        'left_gap_alert': left_gap_alert,
        'right_gap_alert': right_gap_alert,
        'left_span_alert': left_span_alert,
        'right_span_alert': right_span_alert,
        'left_side_strike_point_margin': left_side_strike_point_margin,
        'right_side_strike_point_margin': right_side_strike_point_margin,
        'return_value': result_return_sum,
    }
    iwm_chart_data = {
        'left_data': left_data,
        'right_data': right_data,
        'left_data_f': left_data_f,
        'right_data_f': right_data_f,
        'left_point_list': left_point_list,
        'right_point_list': right_point_list,
        'left_point_list_f': left_point_list_f,
        'right_point_list_f': right_point_list_f,
        'left_point_list_all': left_point_list_all,
        'right_point_list_all': right_point_list_all,
        'left_point_list_all_f': left_point_list_all_f,
        'right_point_list_all_f': right_point_list_all_f,
        'iwm_chart_count': iwm_chart_count,
        'total_point_list': total_point_list,
    }
    return result, result_return_sum, iwm_chart_data, short_term_sum, long_term_sum
    # return result, as_of_now_total_return_sum_price, spx_chart_data, short_term_sum, long_term_sum

def merge_by_hierarchy_spy(list1, list2, list3):
    merged = {}
    to_delete_list1 = set()
    to_delete_list2 = set()
    as_of_now_total_return_sum_price=0
    short_term_sum = 0
    long_term_sum = 0
    left_side_minus_count = 0
    left_side_plus_count = 0
    right_side_minus_count = 0
    right_side_plus_count = 0
    #with in intitial to transaction

    result_return_sum = RelizeProfit(list1, list2)
    # print("4788 result_return_sum", result_return_sum)
    
    for i_idx, i1 in enumerate(list1):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                # print("4816")
                to_delete_list1.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)
    

    #with in transaction
    for i_idx, i1 in enumerate(list2):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                to_delete_list2.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)

    # Delete safely (reverse order)
    list1 = [item for idx, item in enumerate(list1) if idx not in to_delete_list1]
    list2 = [item for idx, item in enumerate(list2) if idx not in to_delete_list2]
    # process both lists
    for item in list1 + list2:
        key = tuple(item["hierarchy"])
        
        if key not in merged:
            merged[key] = item.copy()
    
    # re-generate serial IDs
    result = []
    left_point_list = []
    left_point_list_f = []
    left_point_list_t = []
    left_point_list_t_f = []
    left_point_list_all = []
    left_point_list_all_f = []
    right_point_list = []
    right_point_list_f = []
    right_point_list_t = []
    right_point_list_t_f = []
    right_point_list_all = []
    right_point_list_all_f = []
    for new_id, item in enumerate(merged.values()):
        item["id"] = new_id
        result.append(item)
        if len(item['hierarchy']) == 3:
            if item['hierarchy'][1]  in ('Left Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4882 current_date", current_date)
                # print("4883 expiry_date", expiry_date)
                if current_date == expiry_date:
                    left_point_list_all.append(item)
                    left_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    left_point_list_all_f.append(item)
                    left_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    left_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    left_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    left_side_minus_count+=1
                else:
                    left_side_plus_count+=1
            if item['hierarchy'][1]  in ('Right Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4895 current_date", current_date)
                # print("4896 expiry_date", expiry_date)
                if current_date == expiry_date:
                    right_point_list_all.append(item)
                    right_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    right_point_list_all_f.append(item)
                    right_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    right_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    right_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    right_side_minus_count+=1
                else:
                    right_side_plus_count+=1

            if int(item["side"]) == -1:
                short_term_sum = round(short_term_sum+(float(item["side"]) * float(item["price"])), 2)
            else:
                long_term_sum = round(long_term_sum+(float(item["side"]) * float(item["price"])), 2)
    
    # print("4910 left_point_list_t", left_point_list_t)
    # print("4911 right_point_list_t", right_point_list_t)
    # print("4912 left_point_list_all", left_point_list_all)
    left_point_list_min = min(left_point_list_t, default=None)
    right_point_list_min = min(right_point_list_t, default=None)
    left_point_list_min_f = min(left_point_list_t_f, default=None)
    right_point_list_min_f = min(right_point_list_t_f, default=None)
    total_point_list = left_point_list + right_point_list
    left_point_start = 0
    left_point_end = 0
    right_point_start = 0
    right_point_end = 0
    left_point_start_f = 0
    left_point_end_f = 0
    right_point_start_f = 0
    right_point_end_f = 0
    if left_point_list_min is not None:
        left_point_start = left_point_list_min - 30
        left_point_end = left_point_list_min + 30
    if right_point_list_min is not None:
        right_point_start = right_point_list_min - 30
        right_point_end = right_point_list_min + 30
    if left_point_list_min_f is not None:
        left_point_start_f = left_point_list_min_f - 30
        left_point_end_f = left_point_list_min_f + 30
    if right_point_list_min_f is not None:
        right_point_start_f = right_point_list_min_f - 30
        right_point_end_f = right_point_list_min_f + 30

    left_data = []
    right_data = []
    left_data_f = []
    right_data_f = []
    # print("4887")
    for i in range(left_point_start, left_point_end, 1):
        left_data.append(i)
    for i in range(right_point_start, right_point_end, 1):
        right_data.append(i)
    for i in range(left_point_start_f, left_point_end_f, 1):
        left_data_f.append(i)
    for i in range(right_point_start_f, right_point_end_f, 1):
        right_data_f.append(i)
    # print("4891 left_data", left_data)    
    # print("4892 right_data", right_data)  
    # print("4918 left_side_minus_count, left_side_plus_count", left_side_minus_count, left_side_plus_count)  
    # print("4919 right_side_minus_count, right_side_plus_count", right_side_minus_count, right_side_plus_count)  
    # print("4921 total_point_list", total_point_list) 
    # print("4922 left_data", left_data)  
    # print("4922 left_point_list_all", left_point_list_all)
    minus_left_point_list = []
    minus_right_point_list = []
    left_side_strike_point_minus = []
    left_side_strike_point_plus = []
    right_side_strike_point_minus = []
    right_side_strike_point_plus = []
    left_side_price_sum = 0
    for ld in left_data:
        for lpla in left_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = left_point_list.count(int(lpla['strike_point']))
                minus_left_point_list.append(int(lpla['strike_point']))
                left_side_price_sum = round(left_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                left_side_strike_point_minus.append(int(lpla['strike_point']))
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                left_side_strike_point_plus.append(int(lpla['strike_point']))

    max_left_span = int(min(left_point_list, default=0) + (left_side_price_sum/2))
    left_side_strike_point_margin = 0
    try:
        left_side_strike_point_margin = abs(((sum(left_side_strike_point_plus) / len(left_side_strike_point_plus))-(sum(left_side_strike_point_minus) / len(left_side_strike_point_minus)))*100)
    except:
        left_side_strike_point_margin = 0
    right_side_price_sum = 0
    for ld in right_data:
        for lpla in right_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_minus.append(int(lpla['strike_point']))

            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_plus.append(int(lpla['strike_point']))

    max_right_span = int(max(right_point_list, default=0) - (right_side_price_sum/2))
    gap_or_overlap = (int(min(right_point_list, default=0) + (right_side_price_sum/2) - int(max(left_point_list, default=0) - (left_side_price_sum/2))))
    gap_or_overlap_text = f'{gap_or_overlap} ({int(max(left_point_list, default=0) - (left_side_price_sum/2))}, {int(min(right_point_list, default=0) + (right_side_price_sum/2))})'
    right_side_strike_point_margin = 0
    try:
        right_side_strike_point_margin = abs(((sum(right_side_strike_point_plus) / len(right_side_strike_point_plus))-(sum(right_side_strike_point_minus) / len(right_side_strike_point_minus)))*100)
    except:
        right_side_strike_point_margin = 0 

    if len(list3) !=0:
        left_point_list.append(int(list3[0]['strike_point']))
        right_point_list.append(int(list3[0]['strike_point']))

    left_gap_alert = 0
    left_span_alert = 0
    if len(list3) !=0:
        left_gap_alert = int((abs(max(minus_left_point_list, default=0) - abs(left_side_price_sum/2)))-(int(list3[0]['strike_point'])))
        left_span_alert = int((max_left_span) - int(list3[0]['strike_point']))
    right_gap_alert = 0
    right_span_alert = 0
    if len(list3) !=0:
        right_gap_alert = int((int(list3[0]['strike_point']) - (abs(min(minus_right_point_list, default=0) - abs(right_side_price_sum/2)))))
        right_span_alert = int(int(list3[0]['strike_point']) - max_right_span)

    
    left_side_margin_gap = 0
    right_side_margin_gap = 0
    margin_gap_any = int(left_side_strike_point_margin) - int(right_side_strike_point_margin)
    print("6879 margin_gap_any", margin_gap_any)
    if margin_gap_any == -1:
        left_side_margin_gap = margin_gap_any
    elif margin_gap_any == 1:
        right_side_margin_gap = margin_gap_any


    fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy.json'
    f = open(fileName)
    data = json.load(f)
    b_array_data = data['data']
    print("6890 b_array_data", b_array_data)
    break_even_point = []
    break_even_point_max = []
    left_strike_point_data = []
    right_strike_point_data = []
    if len(b_array_data) != 0:
        # print("6892  b_array_data[0]['left_data']",  b_array_data[0]['left_data'])
        # print("6892  b_array_data[0]['right_data']",   b_array_data[0]['right_data'])
        for l_data in b_array_data[0]['left_data']:
            # print("6898 l_data", l_data)
            break_even_point.append(
                f"left Data: {l_data['strike_point']}, "
                + str(int(float(l_data['strike_point']) - float(l_data['price'])))
            )
            break_even_point_max.append(int(float(l_data['strike_point']) - float(l_data['price'])))
            left_strike_point_data.append(int(l_data['strike_point']))

        for r_data in  b_array_data[0]['right_data']:
            # print("6902 r_data", r_data)
            
            break_even_point.append( 
                f"right Data: {r_data['strike_point']}, "
                + str(int(float(r_data['strike_point']) - float(r_data['price'])))
            )
            break_even_point_max.append(int(float(r_data['strike_point']) - float(r_data['price'])))
            # break_even_point.append(f"left Data: {r_data['strike_point']} - {r_data['price']} = "+int(float(r_data['strike_point'])-float(r_data['price'])))
            right_strike_point_data.append(int(r_data['strike_point']))
    
    # print("6899 break_even_point", break_even_point)
    max_BE_point =  max(break_even_point_max)
   
    close_out_point = [
        ((a, b), int((a + b) / 2))
        for a, b in product(left_strike_point_data, right_strike_point_data)
    ]
    # print("close_out_point", close_out_point)

    spy_chart_count = {
        "short_term_sum": short_term_sum,
        "long_term_sum": long_term_sum,
        "left_side_minus_count": left_side_minus_count,
        "left_side_plus_count": left_side_plus_count,
        "right_side_minus_count": right_side_minus_count,
        "right_side_plus_count": right_side_plus_count,
        'max_left_span': max_left_span,
        'max_right_span': max_right_span,
        'gap_or_overlap': gap_or_overlap,
        'gap_or_overlap_text': gap_or_overlap_text,
        'left_gap_alert': left_gap_alert,
        'right_gap_alert': right_gap_alert,
        'left_span_alert': left_span_alert,
        'right_span_alert': right_span_alert,
        'left_side_strike_point_margin': left_side_strike_point_margin,
        'right_side_strike_point_margin': right_side_strike_point_margin,
        'return_value': result_return_sum,
        'left_side_margin_gap': left_side_margin_gap,
        'right_side_margin_gap': right_side_margin_gap,
        'break_even_point': break_even_point,
        'max_BE_point': max_BE_point,
        'close_out_point': close_out_point,
    }
    spy_chart_data = {
        'left_data': left_data,
        'right_data': right_data,
        'left_data_f': left_data_f,
        'right_data_f': right_data_f,
        'left_point_list': left_point_list,
        'right_point_list': right_point_list,
        'left_point_list_f': left_point_list_f,
        'right_point_list_f': right_point_list_f,
        'left_point_list_all': left_point_list_all,
        'right_point_list_all': right_point_list_all,
        'left_point_list_all_f': left_point_list_all_f,
        'right_point_list_all_f': right_point_list_all_f,
        'spy_chart_count': spy_chart_count,
        'total_point_list': total_point_list,
    }
    return result, result_return_sum, spy_chart_data, short_term_sum, long_term_sum
    # return result, as_of_now_total_return_sum_price, spx_chart_data, short_term_sum, long_term_sum


def merge_by_hierarchy_qqq(list1, list2, list3):
    merged = {}
    to_delete_list1 = set()
    to_delete_list2 = set()
    as_of_now_total_return_sum_price=0
    short_term_sum = 0
    long_term_sum = 0
    left_side_minus_count = 0
    left_side_plus_count = 0
    right_side_minus_count = 0
    right_side_plus_count = 0
    #with in intitial to transaction

    result_return_sum = RelizeProfit(list1, list2)
    
    for i_idx, i1 in enumerate(list1):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                # print("4816")
                to_delete_list1.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)
    

    #with in transaction
    for i_idx, i1 in enumerate(list2):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                to_delete_list2.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)

    # Delete safely (reverse order)
    list1 = [item for idx, item in enumerate(list1) if idx not in to_delete_list1]
    list2 = [item for idx, item in enumerate(list2) if idx not in to_delete_list2]
    # process both lists
    for item in list1 + list2:
        key = tuple(item["hierarchy"])
        
        if key not in merged:
            merged[key] = item.copy()
    
    # re-generate serial IDs
    result = []
    left_point_list = []
    left_point_list_f = []
    left_point_list_t = []
    left_point_list_t_f = []
    left_point_list_all = []
    left_point_list_all_f = []
    right_point_list = []
    right_point_list_f = []
    right_point_list_t = []
    right_point_list_t_f = []
    right_point_list_all = []
    right_point_list_all_f = []
    for new_id, item in enumerate(merged.values()):
        item["id"] = new_id
        result.append(item)
        if len(item['hierarchy']) == 3:
            if item['hierarchy'][1]  in ('Left Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4882 current_date", current_date)
                # print("4883 expiry_date", expiry_date)
                if current_date == expiry_date:
                    left_point_list_all.append(item)
                    left_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    left_point_list_all_f.append(item)
                    left_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    left_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    left_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    left_side_minus_count+=1
                else:
                    left_side_plus_count+=1
            if item['hierarchy'][1]  in ('Right Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4895 current_date", current_date)
                # print("4896 expiry_date", expiry_date)
                if current_date == expiry_date:
                    right_point_list_all.append(item)
                    right_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    right_point_list_all_f.append(item)
                    right_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    right_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    right_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    right_side_minus_count+=1
                else:
                    right_side_plus_count+=1

            if int(item["side"]) == -1:
                short_term_sum = round(short_term_sum+(float(item["side"]) * float(item["price"])), 2)
            else:
                long_term_sum = round(long_term_sum+(float(item["side"]) * float(item["price"])), 2)
    
    # print("4910 left_point_list_t", left_point_list_t)
    # print("4911 right_point_list_t", right_point_list_t)
    # print("4912 left_point_list_all", left_point_list_all)
    left_point_list_min = min(left_point_list_t, default=None)
    right_point_list_min = min(right_point_list_t, default=None)
    left_point_list_min_f = min(left_point_list_t_f, default=None)
    right_point_list_min_f = min(right_point_list_t_f, default=None)
    total_point_list = left_point_list + right_point_list
    left_point_start = 0
    left_point_end = 0
    right_point_start = 0
    right_point_end = 0
    left_point_start_f = 0
    left_point_end_f = 0
    right_point_start_f = 0
    right_point_end_f = 0
    if left_point_list_min is not None:
        left_point_start = left_point_list_min - 30
        left_point_end = left_point_list_min + 30
    if right_point_list_min is not None:
        right_point_start = right_point_list_min - 30
        right_point_end = right_point_list_min + 30
    if left_point_list_min_f is not None:
        left_point_start_f = left_point_list_min_f - 30
        left_point_end_f = left_point_list_min_f + 30
    if right_point_list_min_f is not None:
        right_point_start_f = right_point_list_min_f - 30
        right_point_end_f = right_point_list_min_f + 30

    left_data = []
    right_data = []
    left_data_f = []
    right_data_f = []
    # print("4887")
    for i in range(left_point_start, left_point_end, 1):
        left_data.append(i)
    for i in range(right_point_start, right_point_end, 1):
        right_data.append(i)
    for i in range(left_point_start_f, left_point_end_f, 1):
        left_data_f.append(i)
    for i in range(right_point_start_f, right_point_end_f, 1):
        right_data_f.append(i)
   
    minus_left_point_list = []
    minus_right_point_list = []
    left_side_strike_point_minus = []
    left_side_strike_point_plus = []
    right_side_strike_point_minus = []
    right_side_strike_point_plus = []
    left_side_price_sum = 0
    for ld in left_data:
        for lpla in left_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = left_point_list.count(int(lpla['strike_point']))
                minus_left_point_list.append(int(lpla['strike_point']))
                left_side_price_sum = round(left_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                left_side_strike_point_minus.append(int(lpla['strike_point']))
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                left_side_strike_point_plus.append(int(lpla['strike_point']))

    max_left_span = int(min(left_point_list, default=0) + (left_side_price_sum/2))
    left_side_strike_point_margin = 0
    try:
        left_side_strike_point_margin = abs(((sum(left_side_strike_point_plus) / len(left_side_strike_point_plus))-(sum(left_side_strike_point_minus) / len(left_side_strike_point_minus)))*100)
    except:
        left_side_strike_point_margin = 0
    right_side_price_sum = 0
    for ld in right_data:
        for lpla in right_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_minus.append(int(lpla['strike_point']))

            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_plus.append(int(lpla['strike_point']))

    max_right_span = int(max(right_point_list, default=0) - (right_side_price_sum/2))
    gap_or_overlap = (int(min(right_point_list, default=0) + (right_side_price_sum/2) - int(max(left_point_list, default=0) - (left_side_price_sum/2))))
    gap_or_overlap_text = f'{gap_or_overlap} ({int(max(left_point_list, default=0) - (left_side_price_sum/2))}, {int(min(right_point_list, default=0) + (right_side_price_sum/2))})'
    right_side_strike_point_margin = 0
    try:
        right_side_strike_point_margin = abs(((sum(right_side_strike_point_plus) / len(right_side_strike_point_plus))-(sum(right_side_strike_point_minus) / len(right_side_strike_point_minus)))*100)
    except:
        right_side_strike_point_margin = 0 

    if len(list3) !=0:
        left_point_list.append(int(list3[0]['strike_point']))
        right_point_list.append(int(list3[0]['strike_point']))

    left_gap_alert = 0
    left_span_alert = 0
    if len(list3) !=0:
        left_gap_alert = int((abs(max(minus_left_point_list, default=0) - abs(left_side_price_sum/2)))-(int(list3[0]['strike_point'])))
        left_span_alert = int((max_left_span) - int(list3[0]['strike_point']))
    right_gap_alert = 0
    right_span_alert = 0
    if len(list3) !=0:
        right_gap_alert = int((int(list3[0]['strike_point']) - (abs(min(minus_right_point_list, default=0) - abs(right_side_price_sum/2)))))
        right_span_alert = int(int(list3[0]['strike_point']) - max_right_span)

    qqq_chart_count = {
        "short_term_sum": short_term_sum,
        "long_term_sum": long_term_sum,
        "left_side_minus_count": left_side_minus_count,
        "left_side_plus_count": left_side_plus_count,
        "right_side_minus_count": right_side_minus_count,
        "right_side_plus_count": right_side_plus_count,
        'max_left_span': max_left_span,
        'max_right_span': max_right_span,
        'gap_or_overlap': gap_or_overlap,
        'gap_or_overlap_text': gap_or_overlap_text,
        'left_gap_alert': left_gap_alert,
        'right_gap_alert': right_gap_alert,
        'left_span_alert': left_span_alert,
        'right_span_alert': right_span_alert,
        'left_side_strike_point_margin': left_side_strike_point_margin,
        'right_side_strike_point_margin': right_side_strike_point_margin,
        'return_value': result_return_sum,
    }
    qqq_chart_data = {
        'left_data': left_data,
        'right_data': right_data,
        'left_data_f': left_data_f,
        'right_data_f': right_data_f,
        'left_point_list': left_point_list,
        'right_point_list': right_point_list,
        'left_point_list_f': left_point_list_f,
        'right_point_list_f': right_point_list_f,
        'left_point_list_all': left_point_list_all,
        'right_point_list_all': right_point_list_all,
        'left_point_list_all_f': left_point_list_all_f,
        'right_point_list_all_f': right_point_list_all_f,
        'qqq_chart_count': qqq_chart_count,
        'total_point_list': total_point_list,
    }
    return result, result_return_sum, qqq_chart_data, short_term_sum, long_term_sum
    # return result, as_of_now_total_return_sum_price, spx_chart_data, short_term_sum, long_term_sum

def merge_by_hierarchy_xsp(list1, list2, list3):
    merged = {}
    to_delete_list1 = set()
    to_delete_list2 = set()
    as_of_now_total_return_sum_price=0
    short_term_sum = 0
    long_term_sum = 0
    left_side_minus_count = 0
    left_side_plus_count = 0
    right_side_minus_count = 0
    right_side_plus_count = 0
    #with in intitial to transaction

    result_return_sum = RelizeProfit(list1, list2)
    # print("4788 result_return_sum", result_return_sum)
    
    for i_idx, i1 in enumerate(list1):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                # print("4816")
                to_delete_list1.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)
    

    #with in transaction
    for i_idx, i1 in enumerate(list2):
        if len(i1['hierarchy']) != 3:
            continue

        for j_idx, j1 in enumerate(list2):
            if len(j1['hierarchy']) != 3:
                continue

            # Match Left Data or Right Data only
            if i1['hierarchy'][1] != j1['hierarchy'][1]:
                continue

            if i1['hierarchy'][1] not in ('Left Data', 'Right Data'):
                continue

            # Convert side to int safely
            try:
                side_i = int(i1['side'])
                side_j = int(j1['side'])
            except ValueError:
                continue

            # Matching conditions
            if (
                int(i1['strike_point']) == int(j1['strike_point']) and
                i1['exp_date'] == j1['exp_date'] and
                (
                    (side_i == -1 and side_j == 1) or
                    (side_i == 1 and side_j == -1)
                )
            ):
                to_delete_list2.add(i_idx)
                to_delete_list2.add(j_idx)
                as_of_now_total_return_sum_price= round(float(as_of_now_total_return_sum_price)+(float(i1['price'])*float(i1['side']))+(float(j1['price'])*float(j1['side'])), 2)

    # Delete safely (reverse order)
    list1 = [item for idx, item in enumerate(list1) if idx not in to_delete_list1]
    list2 = [item for idx, item in enumerate(list2) if idx not in to_delete_list2]
    # process both lists
    for item in list1 + list2:
        key = tuple(item["hierarchy"])
        
        if key not in merged:
            merged[key] = item.copy()
    
    # re-generate serial IDs
    result = []
    left_point_list = []
    left_point_list_f = []
    left_point_list_t = []
    left_point_list_t_f = []
    left_point_list_all = []
    left_point_list_all_f = []
    right_point_list = []
    right_point_list_f = []
    right_point_list_t = []
    right_point_list_t_f = []
    right_point_list_all = []
    right_point_list_all_f = []
    for new_id, item in enumerate(merged.values()):
        item["id"] = new_id
        result.append(item)
        if len(item['hierarchy']) == 3:
            if item['hierarchy'][1]  in ('Left Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4882 current_date", current_date)
                # print("4883 expiry_date", expiry_date)
                if current_date == expiry_date:
                    left_point_list_all.append(item)
                    left_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    left_point_list_all_f.append(item)
                    left_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    left_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    left_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    left_side_minus_count+=1
                else:
                    left_side_plus_count+=1
            if item['hierarchy'][1]  in ('Right Data'):
                expiry_date = datetime.strptime(item['exp_date'], '%Y-%m-%d').date()
                current_date = date.today()
                # print("4895 current_date", current_date)
                # print("4896 expiry_date", expiry_date)
                if current_date == expiry_date:
                    right_point_list_all.append(item)
                    right_point_list.append(int(item['strike_point']))
                if current_date < expiry_date:
                    right_point_list_all_f.append(item)
                    right_point_list_f.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date == expiry_date:
                    right_point_list_t.append(int(item['strike_point']))
                if int(item["side"]) == -1 and current_date < expiry_date:
                    right_point_list_t_f.append(int(item['strike_point']))

                if int(item["side"]) == -1:
                    right_side_minus_count+=1
                else:
                    right_side_plus_count+=1

            if int(item["side"]) == -1:
                short_term_sum = round(short_term_sum+(float(item["side"]) * float(item["price"])), 2)
            else:
                long_term_sum = round(long_term_sum+(float(item["side"]) * float(item["price"])), 2)
    
    # print("4910 left_point_list_t", left_point_list_t)
    # print("4911 right_point_list_t", right_point_list_t)
    # print("4912 left_point_list_all", left_point_list_all)
    left_point_list_min = min(left_point_list_t, default=None)
    right_point_list_min = min(right_point_list_t, default=None)
    left_point_list_min_f = min(left_point_list_t_f, default=None)
    right_point_list_min_f = min(right_point_list_t_f, default=None)
    total_point_list = left_point_list + right_point_list
    left_point_start = 0
    left_point_end = 0
    right_point_start = 0
    right_point_end = 0
    left_point_start_f = 0
    left_point_end_f = 0
    right_point_start_f = 0
    right_point_end_f = 0
    if left_point_list_min is not None:
        left_point_start = left_point_list_min - 30
        left_point_end = left_point_list_min + 30
    if right_point_list_min is not None:
        right_point_start = right_point_list_min - 30
        right_point_end = right_point_list_min + 30
    if left_point_list_min_f is not None:
        left_point_start_f = left_point_list_min_f - 30
        left_point_end_f = left_point_list_min_f + 30
    if right_point_list_min_f is not None:
        right_point_start_f = right_point_list_min_f - 30
        right_point_end_f = right_point_list_min_f + 30

    left_data = []
    right_data = []
    left_data_f = []
    right_data_f = []
    # print("4887")
    for i in range(left_point_start, left_point_end, 1):
        left_data.append(i)
    for i in range(right_point_start, right_point_end, 1):
        right_data.append(i)
    for i in range(left_point_start_f, left_point_end_f, 1):
        left_data_f.append(i)
    for i in range(right_point_start_f, right_point_end_f, 1):
        right_data_f.append(i)
    # print("4891 left_data", left_data)    
    # print("4892 right_data", right_data)  
    # print("4918 left_side_minus_count, left_side_plus_count", left_side_minus_count, left_side_plus_count)  
    # print("4919 right_side_minus_count, right_side_plus_count", right_side_minus_count, right_side_plus_count)  
    # print("4921 total_point_list", total_point_list) 
    # print("4922 left_data", left_data)  
    # print("4922 left_point_list_all", left_point_list_all)
    minus_left_point_list = []
    minus_right_point_list = []
    left_side_strike_point_minus = []
    left_side_strike_point_plus = []
    right_side_strike_point_minus = []
    right_side_strike_point_plus = []
    left_side_price_sum = 0
    for ld in left_data:
        for lpla in left_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = left_point_list.count(int(lpla['strike_point']))
                minus_left_point_list.append(int(lpla['strike_point']))
                left_side_price_sum = round(left_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                left_side_strike_point_minus.append(int(lpla['strike_point']))
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                left_side_strike_point_plus.append(int(lpla['strike_point']))

    max_left_span = int(min(left_point_list, default=0) + (left_side_price_sum/2))
    left_side_strike_point_margin = 0
    try:
        left_side_strike_point_margin = abs(((sum(left_side_strike_point_plus) / len(left_side_strike_point_plus))-(sum(left_side_strike_point_minus) / len(left_side_strike_point_minus)))*100)
    except:
        left_side_strike_point_margin = 0
    right_side_price_sum = 0
    for ld in right_data:
        for lpla in right_point_list_all:
            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == -1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_minus.append(int(lpla['strike_point']))

            if int(ld) == int(lpla['strike_point']) and int(lpla["side"]) == 1:
                count_number = right_point_list.count(int(lpla['strike_point']))
                minus_right_point_list.append(int(lpla['strike_point']))
                right_side_price_sum = round(right_side_price_sum+(float(lpla["side"]) * float(lpla["price"]) * float(count_number)))
                right_side_strike_point_plus.append(int(lpla['strike_point']))

    max_right_span = int(max(right_point_list, default=0) - (right_side_price_sum/2))
    gap_or_overlap = (int(min(right_point_list, default=0) + (right_side_price_sum/2) - int(max(left_point_list, default=0) - (left_side_price_sum/2))))
    gap_or_overlap_text = f'{gap_or_overlap} ({int(max(left_point_list, default=0) - (left_side_price_sum/2))}, {int(min(right_point_list, default=0) + (right_side_price_sum/2))})'
    right_side_strike_point_margin = 0
    try:
        right_side_strike_point_margin = abs(((sum(right_side_strike_point_plus) / len(right_side_strike_point_plus))-(sum(right_side_strike_point_minus) / len(right_side_strike_point_minus)))*100)
    except:
        right_side_strike_point_margin = 0 

    if len(list3) !=0:
        left_point_list.append(int(list3[0]['strike_point']))
        right_point_list.append(int(list3[0]['strike_point']))

    left_gap_alert = 0
    left_span_alert = 0
    if len(list3) !=0:
        left_gap_alert = int((abs(max(minus_left_point_list, default=0) - abs(left_side_price_sum/2)))-(int(list3[0]['strike_point'])))
        left_span_alert = int((max_left_span) - int(list3[0]['strike_point']))
    right_gap_alert = 0
    right_span_alert = 0
    if len(list3) !=0:
        right_gap_alert = int((int(list3[0]['strike_point']) - (abs(min(minus_right_point_list, default=0) - abs(right_side_price_sum/2)))))
        right_span_alert = int(int(list3[0]['strike_point']) - max_right_span)

    xsp_chart_count = {
        "short_term_sum": short_term_sum,
        "long_term_sum": long_term_sum,
        "left_side_minus_count": left_side_minus_count,
        "left_side_plus_count": left_side_plus_count,
        "right_side_minus_count": right_side_minus_count,
        "right_side_plus_count": right_side_plus_count,
        'max_left_span': max_left_span,
        'max_right_span': max_right_span,
        'gap_or_overlap': gap_or_overlap,
        'gap_or_overlap_text': gap_or_overlap_text,
        'left_gap_alert': left_gap_alert,
        'right_gap_alert': right_gap_alert,
        'left_span_alert': left_span_alert,
        'right_span_alert': right_span_alert,
        'left_side_strike_point_margin': left_side_strike_point_margin,
        'right_side_strike_point_margin': right_side_strike_point_margin,
        'return_value': result_return_sum,
    }
    xsp_chart_data = {
        'left_data': left_data,
        'right_data': right_data,
        'left_data_f': left_data_f,
        'right_data_f': right_data_f,
        'left_point_list': left_point_list,
        'right_point_list': right_point_list,
        'left_point_list_f': left_point_list_f,
        'right_point_list_f': right_point_list_f,
        'left_point_list_all': left_point_list_all,
        'right_point_list_all': right_point_list_all,
        'left_point_list_all_f': left_point_list_all_f,
        'right_point_list_all_f': right_point_list_all_f,
        'xsp_chart_count': xsp_chart_count,
        'total_point_list': total_point_list,
    }
    return result, result_return_sum, xsp_chart_data, short_term_sum, long_term_sum
    # return result, as_of_now_total_return_sum_price, spx_chart_data, short_term_sum, long_term_sum



from collections import defaultdict
def merge_lists(list1, list2):
    datalist = []
    current_id = 0
    # print("4456 list1", list1)
    # print("4457 list2", list2)
    # for source_list in (list1, list2):
    #     print("4459 source_list", source_list)
        
    #     for item in source_list:

    #         # Process left_data
    #         for ld in item.get("left_data", []):
    #             obj = ld.copy()
    #             obj['total_price'] = round(float(obj['side']) * float(obj['price']), 2)
    #             obj["lrd"] = "Left Data"
    #             obj["id"] = current_id
    #             datalist.append(obj)
    #             current_id += 1

    #         # Process right_data
    #         for rd in item.get("right_data", []):
    #             obj = rd.copy()
    #             obj['total_price'] = round(float(obj['side']) * float(obj['price']), 2)
    #             obj["lrd"] = "Right Data"
    #             obj["id"] = current_id
    #             datalist.append(obj)
    #             current_id += 1

    # Process list1
    for item in list1:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
            obj["lrd"] = "L I"
            obj["id"] = current_id
            datalist.append(obj)
            current_id += 1

        for rd in item.get("right_data", []):
            obj = rd.copy()
            obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
            obj["lrd"] = "R I"
            obj["id"] = current_id
            datalist.append(obj)
            current_id += 1

    # Process list2
    for item in list2:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
            obj["lrd"] = "L T"
            obj["id"] = current_id
            datalist.append(obj)
            current_id += 1

        for rd in item.get("right_data", []):
            obj = rd.copy()
            obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
            obj["lrd"] = "R T"
            obj["id"] = current_id
            datalist.append(obj)
            current_id += 1

    
   
    gross_total = 0
    for dlist in datalist:
        gross_total= round(float(gross_total) + float(dlist['total_price']), 2)

    group_totals = defaultdict(float)
    for d in datalist:
        group_id = d.get("group_id")
        # skip empty group_id (Gross Total row)
        if not group_id:
            continue
        group_totals[group_id] += float(d["total_price"])
    # round results
    group_totals = {k: round(v, 2) for k, v in group_totals.items()}         
    for group, total in group_totals.items():
        datalist.append({
            "group_id": group,
            "transaction_date": "",
            "sym_id": "",
            "strike_point": "",
            "side": "",
            "price": "Gross Total",
            "c_strike": "",
            "exp_date": "",
            "V_gap": "",
            "H_gap": "",
            "total_price": total,
            "lrd": "",
            "id": current_id
        })
        current_id+=1
    
    gross_total_object = {
        "group_id": "",
        "transaction_date": "",
        "sym_id": "",
        "strike_point": "",
        "side": "",
        "price": "Gross Total",
        "c_strike": "",
        "exp_date": "",
        "V_gap": "",
        "H_gap": "",
        "total_price": gross_total,
        "lrd": "",
        "id": current_id
    }
    datalist.append(gross_total_object)
    return datalist, gross_total

def merge_lists_spx(list1, list2, list3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price):
    datalist = []
    current_id = 0
    # short_term_sum = 0
    # long_term_sum = 0

    # Process list1
    for item in list1:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            # print("5203 expiry_date", expiry_date)
            # print("5204 current_date", current_date)
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

    # Process list2
    for item in list2:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
    
   
    gross_total = 0
    for dlist in datalist:
        gross_total= round(float(gross_total) + float(dlist['total_price']), 2)

    group_totals = defaultdict(float)
    for d in datalist:
        group_id = d.get("group_id")
        # skip empty group_id (Gross Total row)
        if not group_id:
            continue
        group_totals[group_id] += float(d["total_price"])
    # round results
    group_totals = {k: round(v, 2) for k, v in group_totals.items()}         
    # for group, total in group_totals.items():
    #     datalist.append({
    #         "group_id": group,
    #         "transaction_date": "",
    #         "strike_point": "",
    #         "side": "",
    #         "price": "Gross Total",
    #         "exp_date": "",
    #         "total_price": total,
    #         "lrd": "",
    #         "id": current_id
    #     })
    #     current_id+=1
    
    result = []
    result_c = []
    current_index = 0
    current_index_c = 0
    total_investment = 0
    as_of_now_total_return = 0.0
    output_as_of_now_total_return_sum_price = calculate_group_wise_return_spx(list1, list2)
    # print("output_as_of_now_total_return_sum_price", output_as_of_now_total_return_sum_price)
    # print("5114 total_investment", total_investment)
    for item in list1:
        left_item = item["left_data"]
        # print("5117 left_item", left_item)
        # if len(left) == 2:
        #     if left[0]["group_id"] == left[1]["group_id"]:
        #         print("5120")
        for left in left_item:
            expiry_date = datetime.strptime(left['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(left["price"])*float(left["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0

        right_item = item["right_data"]
        # if len(right) == 2:
        #     print("5129")
        #     if right[0]["group_id"] == right[1]["group_id"]:
        #         print("5131")
        for right in right_item:
            expiry_date = datetime.strptime(right['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(right["price"])*float(right["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0
                    
    # print("5137 total_investment", total_investment)
    # print("4697")
    groups = defaultdict(list)

    # for item in list3:
    #     for row in item["left_data"]:
    #         dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
    #         date_hour = dt.strftime("%Y-%m-%d %H") + ' L'  # date + hour

    #         key = (row["group_id"], date_hour)
    #         groups[key].append(row)

    #     for row in item["right_data"]:
    #         dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
    #         date_hour = dt.strftime("%Y-%m-%d %H")+' R'  # date + hour

    #         key = (row["group_id"], date_hour)
    #         groups[key].append(row)

    # # Only same group_id + same date-hour
    # result_p = {k: v for k, v in groups.items() if len(v) > 1}

    # for (group, hour), records in result_p.items():
    #     if len(records) == 2:
    #         if records[0]["group_id"] == records[1]["group_id"]:
    #             d1_c = datetime.strptime(records[0]["exp_date"], "%Y-%m-%d")
    #             d2_c = datetime.strptime(records[1]["exp_date"], "%Y-%m-%d")
                
    #             days_diff_no_of_days_c = round(abs((d2_c - d1_c).days),3)
    #             no_of_weeks_c = round(abs(days_diff_no_of_days_c/7),3)
    #             current_investment_value_c = round((float(records[0]["price"])*float(records[0]["side"]))+(float(records[1]["price"])*float(records[1]["side"])), 2)
    #             as_of_now_total_return_c = 0.0
    #             try:
    #                 as_of_now_total_return_c = output_as_of_now_total_return_sum_price[records[0]["group_id"]]
    #             except:
    #                 as_of_now_total_return_c = 0.0
    #             total_return = round((current_investment_value_c+as_of_now_total_return_c), 2)
                

    #             result_c.append({
    #                 # "group_id": group+' '+hour,
    #                 "no_of_days": days_diff_no_of_days_c,
    #                 "no_of_weeks": no_of_weeks_c,
    #                 "current_investment_value": current_investment_value_c,
    #                 "realize_value": as_of_now_total_return_c,
    #                 "total_return": total_return,
    #                 "id": current_index_c
    #             })

    #             current_index_c = current_index_c+1


    
    short_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Short Total",
        "exp_date": "",
        "total_price": short_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    long_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Long Total",
        "exp_date": "",
        "total_price": long_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    inv_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "INV",
        "exp_date": "",
        "total_price": total_investment,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    return_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Return",
        "exp_date": "",
        "total_price": as_of_now_total_return_sum_price,
        # "total_price": as_of_now_total_return,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    gross_total_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Gross Total",
        "exp_date": "",
        "total_price": gross_total,
        "lrd": "",
        "id": current_id
    }
    datalist.append(short_term_object)
    datalist.append(long_term_object)
    datalist.append(inv_object)
    datalist.append(return_object)
    datalist.append(gross_total_object)
    history_section = {
        "exp_date": next((item["exp_date"] for item in datalist if item["exp_date"]), None),
        "short_total": short_term_sum,
        "long_total": long_term_sum,
        "INV": total_investment,
        "Return": as_of_now_total_return_sum_price,
        "gross_total": gross_total,
    }
    return datalist, gross_total, result_c, history_section

def merge_lists_iwm(list1, list2, list3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price):
    datalist = []
    current_id = 0
    # short_term_sum = 0
    # long_term_sum = 0

    # Process list1
    for item in list1:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            # print("5203 expiry_date", expiry_date)
            # print("5204 current_date", current_date)
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

    # Process list2
    for item in list2:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
    
   
    gross_total = 0
    for dlist in datalist:
        gross_total= round(float(gross_total) + float(dlist['total_price']), 2)

    group_totals = defaultdict(float)
    for d in datalist:
        group_id = d.get("group_id")
        # skip empty group_id (Gross Total row)
        if not group_id:
            continue
        group_totals[group_id] += float(d["total_price"])
    # round results
    group_totals = {k: round(v, 2) for k, v in group_totals.items()}         
    # for group, total in group_totals.items():
    #     datalist.append({
    #         "group_id": group,
    #         "transaction_date": "",
    #         "strike_point": "",
    #         "side": "",
    #         "price": "Gross Total",
    #         "exp_date": "",
    #         "total_price": total,
    #         "lrd": "",
    #         "id": current_id
    #     })
    #     current_id+=1
    
    result = []
    result_c = []
    current_index = 0
    current_index_c = 0
    total_investment = 0
    as_of_now_total_return = 0.0
    output_as_of_now_total_return_sum_price = calculate_group_wise_return_iwm(list1, list2)
    # print("output_as_of_now_total_return_sum_price", output_as_of_now_total_return_sum_price)
    # print("5114 total_investment", total_investment)
    for item in list1:
        left_item = item["left_data"]
        # print("5117 left_item", left_item)
        # if len(left) == 2:
        #     if left[0]["group_id"] == left[1]["group_id"]:
        #         print("5120")
        for left in left_item:
            expiry_date = datetime.strptime(left['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(left["price"])*float(left["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0

        right_item = item["right_data"]
        # if len(right) == 2:
        #     print("5129")
        #     if right[0]["group_id"] == right[1]["group_id"]:
        #         print("5131")
        for right in right_item:
            expiry_date = datetime.strptime(right['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(right["price"])*float(right["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0
                    
    # print("5137 total_investment", total_investment)
    # print("4697")
    groups = defaultdict(list)

    
    short_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Short Total",
        "exp_date": "",
        "total_price": short_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    long_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Long Total",
        "exp_date": "",
        "total_price": long_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    inv_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "INV",
        "exp_date": "",
        "total_price": total_investment,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    return_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Return",
        "exp_date": "",
        "total_price": as_of_now_total_return_sum_price,
        # "total_price": as_of_now_total_return,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    gross_total_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Gross Total",
        "exp_date": "",
        "total_price": gross_total,
        "lrd": "",
        "id": current_id
    }
    datalist.append(short_term_object)
    datalist.append(long_term_object)
    datalist.append(inv_object)
    datalist.append(return_object)
    datalist.append(gross_total_object)
    history_section = {
        "exp_date": next((item["exp_date"] for item in datalist if item["exp_date"]), None),
        "short_total": short_term_sum,
        "long_total": long_term_sum,
        "INV": total_investment,
        "Return": as_of_now_total_return_sum_price,
        "gross_total": gross_total,
    }
    return datalist, gross_total, result_c, history_section

def merge_lists_spy(list1, list2, list3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price):
    datalist = []
    current_id = 0
    # short_term_sum = 0
    # long_term_sum = 0

    # Process list1
    for item in list1:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            # print("5203 expiry_date", expiry_date)
            # print("5204 current_date", current_date)
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

    # Process list2
    for item in list2:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
    
   
    gross_total = 0
    for dlist in datalist:
        gross_total= round(float(gross_total) + float(dlist['total_price']), 2)

    group_totals = defaultdict(float)
    for d in datalist:
        group_id = d.get("group_id")
        # skip empty group_id (Gross Total row)
        if not group_id:
            continue
        group_totals[group_id] += float(d["total_price"])
    # round results
    group_totals = {k: round(v, 2) for k, v in group_totals.items()}         
    # for group, total in group_totals.items():
    #     datalist.append({
    #         "group_id": group,
    #         "transaction_date": "",
    #         "strike_point": "",
    #         "side": "",
    #         "price": "Gross Total",
    #         "exp_date": "",
    #         "total_price": total,
    #         "lrd": "",
    #         "id": current_id
    #     })
    #     current_id+=1
    
    result = []
    result_c = []
    current_index = 0
    current_index_c = 0
    total_investment = 0
    as_of_now_total_return = 0.0
    output_as_of_now_total_return_sum_price = calculate_group_wise_return_spy(list1, list2)
    # print("output_as_of_now_total_return_sum_price", output_as_of_now_total_return_sum_price)
    # print("5114 total_investment", total_investment)
    for item in list1:
        left_item = item["left_data"]
        # print("5117 left_item", left_item)
        # if len(left) == 2:
        #     if left[0]["group_id"] == left[1]["group_id"]:
        #         print("5120")
        for left in left_item:
            expiry_date = datetime.strptime(left['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(left["price"])*float(left["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0

        right_item = item["right_data"]
        # if len(right) == 2:
        #     print("5129")
        #     if right[0]["group_id"] == right[1]["group_id"]:
        #         print("5131")
        for right in right_item:
            expiry_date = datetime.strptime(right['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(right["price"])*float(right["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0
                    
    # print("5137 total_investment", total_investment)
    # print("4697")
    groups = defaultdict(list)

    
    short_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Short Total",
        "exp_date": "",
        "total_price": short_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    long_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Long Total",
        "exp_date": "",
        "total_price": long_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    inv_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "INV",
        "exp_date": "",
        "total_price": total_investment,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    return_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Return",
        "exp_date": "",
        "total_price": as_of_now_total_return_sum_price,
        # "total_price": as_of_now_total_return,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    gross_total_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Gross Total",
        "exp_date": "",
        "total_price": gross_total,
        "lrd": "",
        "id": current_id
    }
    datalist.append(short_term_object)
    datalist.append(long_term_object)
    datalist.append(inv_object)
    datalist.append(return_object)
    datalist.append(gross_total_object)
    history_section = {
        "exp_date": next((item["exp_date"] for item in datalist if item["exp_date"]), None),
        "short_total": short_term_sum,
        "long_total": long_term_sum,
        "INV": total_investment,
        "Return": as_of_now_total_return_sum_price,
        "gross_total": gross_total,
    }
    return datalist, gross_total, result_c, history_section


def merge_lists_qqq(list1, list2, list3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price):
    datalist = []
    current_id = 0
    # Process list1
    for item in list1:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            # print("5203 expiry_date", expiry_date)
            # print("5204 current_date", current_date)
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

    # Process list2
    for item in list2:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
    
   
    gross_total = 0
    for dlist in datalist:
        gross_total= round(float(gross_total) + float(dlist['total_price']), 2)

    group_totals = defaultdict(float)
    for d in datalist:
        group_id = d.get("group_id")
        # skip empty group_id (Gross Total row)
        if not group_id:
            continue
        group_totals[group_id] += float(d["total_price"])
    # round results
    group_totals = {k: round(v, 2) for k, v in group_totals.items()}         
    
    result = []
    result_c = []
    current_index = 0
    current_index_c = 0
    total_investment = 0
    as_of_now_total_return = 0.0
    output_as_of_now_total_return_sum_price = calculate_group_wise_return_spy(list1, list2)
    # print("output_as_of_now_total_return_sum_price", output_as_of_now_total_return_sum_price)
    # print("5114 total_investment", total_investment)
    for item in list1:
        left_item = item["left_data"]
       
        for left in left_item:
            expiry_date = datetime.strptime(left['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(left["price"])*float(left["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0

        right_item = item["right_data"]
       
        for right in right_item:
            expiry_date = datetime.strptime(right['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(right["price"])*float(right["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0
                    
    # print("5137 total_investment", total_investment)
    # print("4697")
    groups = defaultdict(list)

    
    short_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Short Total",
        "exp_date": "",
        "total_price": short_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    long_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Long Total",
        "exp_date": "",
        "total_price": long_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    inv_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "INV",
        "exp_date": "",
        "total_price": total_investment,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    return_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Return",
        "exp_date": "",
        "total_price": as_of_now_total_return_sum_price,
        # "total_price": as_of_now_total_return,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    gross_total_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Gross Total",
        "exp_date": "",
        "total_price": gross_total,
        "lrd": "",
        "id": current_id
    }
    datalist.append(short_term_object)
    datalist.append(long_term_object)
    datalist.append(inv_object)
    datalist.append(return_object)
    datalist.append(gross_total_object)
    history_section = {
        "exp_date": next((item["exp_date"] for item in datalist if item["exp_date"]), None),
        "short_total": short_term_sum,
        "long_total": long_term_sum,
        "INV": total_investment,
        "Return": as_of_now_total_return_sum_price,
        "gross_total": gross_total,
    }
    return datalist, gross_total, result_c, history_section

def merge_lists_xsp(list1, list2, list3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price):
    datalist = []
    current_id = 0
    # short_term_sum = 0
    # long_term_sum = 0

    # Process list1
    for item in list1:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            # print("5203 expiry_date", expiry_date)
            # print("5204 current_date", current_date)
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R I"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

    # Process list2
    for item in list2:
        for ld in item.get("left_data", []):
            obj = ld.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "L T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
           

        for rd in item.get("right_data", []):
            obj = rd.copy()
            expiry_date = datetime.strptime(obj['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                obj["total_price"] = round(float(obj["side"]) * float(obj["price"]), 2)
                obj["lrd"] = "R T"
                obj["id"] = current_id
                datalist.append(obj)
                current_id += 1
    
   
    gross_total = 0
    for dlist in datalist:
        gross_total= round(float(gross_total) + float(dlist['total_price']), 2)

    group_totals = defaultdict(float)
    for d in datalist:
        group_id = d.get("group_id")
        # skip empty group_id (Gross Total row)
        if not group_id:
            continue
        group_totals[group_id] += float(d["total_price"])
    # round results
    group_totals = {k: round(v, 2) for k, v in group_totals.items()}         
    # for group, total in group_totals.items():
    #     datalist.append({
    #         "group_id": group,
    #         "transaction_date": "",
    #         "strike_point": "",
    #         "side": "",
    #         "price": "Gross Total",
    #         "exp_date": "",
    #         "total_price": total,
    #         "lrd": "",
    #         "id": current_id
    #     })
    #     current_id+=1
    
    result = []
    result_c = []
    current_index = 0
    current_index_c = 0
    total_investment = 0
    as_of_now_total_return = 0.0
    output_as_of_now_total_return_sum_price = calculate_group_wise_return_xsp(list1, list2)
    # print("output_as_of_now_total_return_sum_price", output_as_of_now_total_return_sum_price)
    # print("5114 total_investment", total_investment)
    for item in list1:
        left_item = item["left_data"]
        # print("5117 left_item", left_item)
        # if len(left) == 2:
        #     if left[0]["group_id"] == left[1]["group_id"]:
        #         print("5120")
        for left in left_item:
            expiry_date = datetime.strptime(left['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(left["price"])*float(left["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0

        right_item = item["right_data"]
        # if len(right) == 2:
        #     print("5129")
        #     if right[0]["group_id"] == right[1]["group_id"]:
        #         print("5131")
        for right in right_item:
            expiry_date = datetime.strptime(right['exp_date'], '%Y-%m-%d').date()
            current_date = date.today()
            if current_date == expiry_date:
                total_investment = round((total_investment+((float(right["price"])*float(right["side"])))), 2)
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left["group_id"]]
                except:
                    as_of_now_total_return = 0.0
                    
    # print("5137 total_investment", total_investment)
    # print("4697")
    groups = defaultdict(list)

    # for item in list3:
    #     for row in item["left_data"]:
    #         dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
    #         date_hour = dt.strftime("%Y-%m-%d %H") + ' L'  # date + hour

    #         key = (row["group_id"], date_hour)
    #         groups[key].append(row)

    #     for row in item["right_data"]:
    #         dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
    #         date_hour = dt.strftime("%Y-%m-%d %H")+' R'  # date + hour

    #         key = (row["group_id"], date_hour)
    #         groups[key].append(row)

    # # Only same group_id + same date-hour
    # result_p = {k: v for k, v in groups.items() if len(v) > 1}

    # for (group, hour), records in result_p.items():
    #     if len(records) == 2:
    #         if records[0]["group_id"] == records[1]["group_id"]:
    #             d1_c = datetime.strptime(records[0]["exp_date"], "%Y-%m-%d")
    #             d2_c = datetime.strptime(records[1]["exp_date"], "%Y-%m-%d")
                
    #             days_diff_no_of_days_c = round(abs((d2_c - d1_c).days),3)
    #             no_of_weeks_c = round(abs(days_diff_no_of_days_c/7),3)
    #             current_investment_value_c = round((float(records[0]["price"])*float(records[0]["side"]))+(float(records[1]["price"])*float(records[1]["side"])), 2)
    #             as_of_now_total_return_c = 0.0
    #             try:
    #                 as_of_now_total_return_c = output_as_of_now_total_return_sum_price[records[0]["group_id"]]
    #             except:
    #                 as_of_now_total_return_c = 0.0
    #             total_return = round((current_investment_value_c+as_of_now_total_return_c), 2)
                

    #             result_c.append({
    #                 # "group_id": group+' '+hour,
    #                 "no_of_days": days_diff_no_of_days_c,
    #                 "no_of_weeks": no_of_weeks_c,
    #                 "current_investment_value": current_investment_value_c,
    #                 "realize_value": as_of_now_total_return_c,
    #                 "total_return": total_return,
    #                 "id": current_index_c
    #             })

    #             current_index_c = current_index_c+1


    
    short_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Short Total",
        "exp_date": "",
        "total_price": short_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    long_term_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Long Total",
        "exp_date": "",
        "total_price": long_term_sum,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    inv_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "INV",
        "exp_date": "",
        "total_price": total_investment,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    return_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Return",
        "exp_date": "",
        "total_price": as_of_now_total_return_sum_price,
        # "total_price": as_of_now_total_return,
        "lrd": "",
        "id": current_id
    }
    current_id+=1
    gross_total_object = {
        "group_id": "",
        "transaction_date": "",
        "strike_point": "",
        "side": "",
        "price": "Gross Total",
        "exp_date": "",
        "total_price": gross_total,
        "lrd": "",
        "id": current_id
    }
    datalist.append(short_term_object)
    datalist.append(long_term_object)
    datalist.append(inv_object)
    datalist.append(return_object)
    datalist.append(gross_total_object)
    history_section = {
        "exp_date": next((item["exp_date"] for item in datalist if item["exp_date"]), None),
        "short_total": short_term_sum,
        "long_total": long_term_sum,
        "INV": total_investment,
        "Return": as_of_now_total_return_sum_price,
        "gross_total": gross_total,
    }
    return datalist, gross_total, result_c, history_section

def calculate_group_wise_return(list1, list2):
    result = {}

    # index list2 by group
    list2_map = {item["group"]: item for item in list2}
    
    as_of_now_total_return_sum_price = 0.0

    for item1 in list1:
        group = item1["group"]

        # as_of_now_total_return_sum_price = 0.0

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["sym_id"] == j1["sym_id"] and
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )


    for item1 in list2:
        group = item1["group"]

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["sym_id"] == j1["sym_id"] and
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )

    result[group] = as_of_now_total_return_sum_price

    return result


def calculate_group_wise_return_spx(list1, list2):
    result = {}

    # index list2 by group
    list2_map = {item["group"]: item for item in list2}
    
    as_of_now_total_return_sum_price = 0.0

    for item1 in list1:
        group = item1["group"]

        # as_of_now_total_return_sum_price = 0.0

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )


    for item1 in list2:
        group = item1["group"]

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )

    result[group] = as_of_now_total_return_sum_price

    return result


def calculate_group_wise_return_iwm(list1, list2):
    result = {}

    # index list2 by group
    list2_map = {item["group"]: item for item in list2}
    
    as_of_now_total_return_sum_price = 0.0

    for item1 in list1:
        group = item1["group"]

        # as_of_now_total_return_sum_price = 0.0

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )


    for item1 in list2:
        group = item1["group"]

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )

    result[group] = as_of_now_total_return_sum_price

    return result

def calculate_group_wise_return_spy(list1, list2):
    result = {}

    # index list2 by group
    list2_map = {item["group"]: item for item in list2}
    
    as_of_now_total_return_sum_price = 0.0

    for item1 in list1:
        group = item1["group"]

        # as_of_now_total_return_sum_price = 0.0

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )


    for item1 in list2:
        group = item1["group"]

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )

    result[group] = as_of_now_total_return_sum_price

    return result

def calculate_group_wise_return_xsp(list1, list2):
    result = {}

    # index list2 by group
    list2_map = {item["group"]: item for item in list2}
    
    as_of_now_total_return_sum_price = 0.0

    for item1 in list1:
        group = item1["group"]

        # as_of_now_total_return_sum_price = 0.0

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )


    for item1 in list2:
        group = item1["group"]

        if group not in list2_map:
            continue

        item2 = list2_map[group]

        for side_key in ["left_data", "right_data"]:
            for i1 in item1[side_key]:
                side_i = int(i1["side"])

                for j1 in item2[side_key]:
                    side_j = int(j1["side"])

                    if (
                        i1["strike_point"] == j1["strike_point"] and
                        i1["exp_date"] == j1["exp_date"] and
                        (
                            (side_i == -1 and side_j == 1) or
                            (side_i == 1 and side_j == -1)
                        )
                    ):
                        as_of_now_total_return_sum_price = round(
                            as_of_now_total_return_sum_price +
                            (float(i1["price"]) * side_i) +
                            (float(j1["price"]) * side_j),
                            2
                        )

    result[group] = as_of_now_total_return_sum_price

    return result


from datetime import datetime
from collections import defaultdict

def detail_result_calculation(data, data2, data3):
    result = []
    result_c = []
    current_index = 0
    current_index_c = 0
    output_as_of_now_total_return_sum_price = calculate_group_wise_return(data, data2)
    for item in data:
        left = item["left_data"]
        if len(left) == 2:
            if left[0]["group_id"] == left[1]["group_id"]:
                d1 = datetime.strptime(left[0]["exp_date"], "%Y-%m-%d")
                d2 = datetime.strptime(left[1]["exp_date"], "%Y-%m-%d")
                
                days_diff_no_of_days = abs((d2 - d1).days)
                no_of_weeks = abs(days_diff_no_of_days/7)
                total_investment = round((float(left[0]["price"])*float(left[0]["side"]))+(float(left[1]["price"])*float(left[1]["side"])), 2)
                total_h_gap = round(float(left[0]["H_gap"])*float(no_of_weeks), 2)
                intial_estimate = round(float(total_h_gap) - float(total_investment), 2)
                as_of_now_total_return = 0.0
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left[0]["group_id"]]
                except:
                    as_of_now_total_return = 0.0
                green_area_red_area = round(total_investment - as_of_now_total_return - float(left[0]["V_gap"]), 2)

                result.append({
                    "group_id": left[0]["group_id"]+' I',
                    "no_of_days": days_diff_no_of_days,
                    "no_of_weeks": no_of_weeks,
                    "total_investment": total_investment,
                    "total_h_gap": total_h_gap,
                    "intial_estimate": intial_estimate,
                    "as_of_now_total_return": as_of_now_total_return,
                    "green_area/red_area": green_area_red_area,
                    "id": current_index
                })

                current_index = current_index+1

    

    # print("4697")
    groups = defaultdict(list)

    for item in data3:
        for row in item["left_data"]:
            dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
            date_hour = dt.strftime("%Y-%m-%d %H") + ' L'  # date + hour

            key = (row["group_id"], date_hour)
            groups[key].append(row)

        for row in item["right_data"]:
            dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
            date_hour = dt.strftime("%Y-%m-%d %H")+' R'  # date + hour

            key = (row["group_id"], date_hour)
            groups[key].append(row)

    # Only same group_id + same date-hour
    result_p = {k: v for k, v in groups.items() if len(v) > 1}

    for (group, hour), records in result_p.items():
        # print("Group:", group)
        # print("Hour :", hour)
        # print("4714 records :", records)

        if len(records) == 2:
            if records[0]["group_id"] == records[1]["group_id"]:
                d1_c = datetime.strptime(records[0]["exp_date"], "%Y-%m-%d")
                d2_c = datetime.strptime(records[1]["exp_date"], "%Y-%m-%d")
                
                days_diff_no_of_days_c = round(abs((d2_c - d1_c).days),3)
                no_of_weeks_c = round(abs(days_diff_no_of_days_c/7),3)
                current_investment_value_c = round((float(records[0]["price"])*float(records[0]["side"]))+(float(records[1]["price"])*float(records[1]["side"])), 2)
                total_h_gap_c = round(float(records[0]["H_gap"])*float(no_of_weeks_c), 2)
                as_of_now_total_return_c = 0.0
                try:
                    as_of_now_total_return_c = output_as_of_now_total_return_sum_price[records[0]["group_id"]]
                except:
                    as_of_now_total_return_c = 0.0
                total_return = round((current_investment_value_c+as_of_now_total_return_c), 2)
                total_estimate = round(float(total_h_gap_c) - float(current_investment_value_c), 2)
                profit_loss_c = round(current_investment_value_c - as_of_now_total_return_c - float(records[0]["V_gap"]), 2)
                

                result_c.append({
                    "group_id": group+' '+hour,
                    "no_of_days": days_diff_no_of_days_c,
                    "no_of_weeks": no_of_weeks_c,
                    "current_investment_value": current_investment_value_c,
                    "total_h_gap": total_h_gap_c,
                    "realize_value": as_of_now_total_return_c,
                    "total_return": total_return,
                    "total_estimate": total_estimate,
                    "profit/loss": profit_loss_c,
                    "id": current_index_c
                })

                current_index_c = current_index_c+1


    # print("4689")
    # for item 5in data3:
    #     left = item["left_data"]
    #     print("4694 left", left)
    #     # print("4502 left", left, len(left))
    #     # if len(left) == 2:
    #     if left[0]["group_id"] == left[1]["group_id"] and :
    #             d1_c = datetime.strptime(left[0]["transaction_date"], "%Y-%m-%dT%H:%M:%S.%fZ")
    #             d2_c = datetime.strptime(left[1]["exp_date"], "%Y-%m-%d")
                
    #             days_diff_no_of_days_c = round(abs((d2_c - d1_c).days),3)
    #             no_of_weeks_c = round(abs(days_diff_no_of_days_c/7),3)
    #             current_investment_value_c = round((float(left[0]["price"])*float(left[0]["side"]))+(float(left[1]["price"])*float(left[1]["side"])), 2)
    #             total_h_gap_c = round(float(left[0]["H_gap"])*float(no_of_weeks_c), 2)
    #             as_of_now_total_return_c = 0.0
    #             try:
    #                 as_of_now_total_return_c = output_as_of_now_total_return_sum_price[left[0]["group_id"]]
    #             except:
    #                 as_of_now_total_return_c = 0.0
    #             profit_loss_c = round(current_investment_value_c - as_of_now_total_return_c - float(left[0]["V_gap"]), 2)
                
    #             print("4711")

    #             result_c.append({
    #                 "group_id": left[0]["group_id"]+' C',
    #                 "no_of_days": days_diff_no_of_days_c,
    #                 "no_of_weeks": no_of_weeks_c,
    #                 "current_investment_value": current_investment_value_c,
    #                 "total_h_gap": total_h_gap_c,
    #                 "realize_value": as_of_now_total_return_c,
    #                 "profit/loss": profit_loss_c,
    #                 "id": current_index_c
    #             })
    #             print("4724 result", result)

    #             current_index_c = current_index_c+1

    # print(result)
    return result, result_c

def detail_result_calculation_spx(data, data2, data3):
    result = []
    result_c = []
    current_index = 0
    current_index_c = 0
    output_as_of_now_total_return_sum_price = calculate_group_wise_return_spx(data, data2)
    for item in data:
        total_investment = 0
        left = item["left_data"]
        if len(left) == 2:
            if left[0]["group_id"] == left[1]["group_id"]:
                d1 = datetime.strptime(left[0]["exp_date"], "%Y-%m-%d")
                d2 = datetime.strptime(left[1]["exp_date"], "%Y-%m-%d")
                
                days_diff_no_of_days = abs((d2 - d1).days)
                no_of_weeks = abs(days_diff_no_of_days/7)
                total_investment += round((float(left[0]["price"])*float(left[0]["side"]))+(float(left[1]["price"])*float(left[1]["side"])), 2)
                as_of_now_total_return = 0.0
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left[0]["group_id"]]
                except:
                    as_of_now_total_return = 0.0

                # result.append({
                #     # "group_id": left[0]["group_id"]+' I',
                #     # "no_of_days": days_diff_no_of_days,
                #     # "no_of_weeks": no_of_weeks,
                #     "total_investment": total_investment,
                #     "as_of_now_total_return": as_of_now_total_return,
                #     "id": current_index
                # })

                # current_index = current_index+1

        right = item["right_data"]
        if len(right) == 2:
            if right[0]["group_id"] == right[1]["group_id"]:
                total_investment += round((float(right[0]["price"])*float(right[0]["side"]))+(float(right[1]["price"])*float(right[1]["side"])), 2)
                as_of_now_total_return = 0.0
                try:
                    as_of_now_total_return = output_as_of_now_total_return_sum_price[left[0]["group_id"]]
                except:
                    as_of_now_total_return = 0.0


        result.append({
            "total_investment": total_investment,
            "as_of_now_total_return": as_of_now_total_return,
            "id": current_index
        })

        current_index = current_index+1

    # print("4697")
    groups = defaultdict(list)

    for item in data3:
        for row in item["left_data"]:
            dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
            date_hour = dt.strftime("%Y-%m-%d %H") + ' L'  # date + hour

            key = (row["group_id"], date_hour)
            groups[key].append(row)

        for row in item["right_data"]:
            dt = datetime.fromisoformat(row["transaction_date"].replace("Z", ""))
            date_hour = dt.strftime("%Y-%m-%d %H")+' R'  # date + hour

            key = (row["group_id"], date_hour)
            groups[key].append(row)

    # Only same group_id + same date-hour
    result_p = {k: v for k, v in groups.items() if len(v) > 1}

    for (group, hour), records in result_p.items():
        # print("Group:", group)
        # print("Hour :", hour)
        # print("4714 records :", records)

        if len(records) == 2:
            if records[0]["group_id"] == records[1]["group_id"]:
                d1_c = datetime.strptime(records[0]["exp_date"], "%Y-%m-%d")
                d2_c = datetime.strptime(records[1]["exp_date"], "%Y-%m-%d")
                
                days_diff_no_of_days_c = round(abs((d2_c - d1_c).days),3)
                no_of_weeks_c = round(abs(days_diff_no_of_days_c/7),3)
                current_investment_value_c = round((float(records[0]["price"])*float(records[0]["side"]))+(float(records[1]["price"])*float(records[1]["side"])), 2)
                as_of_now_total_return_c = 0.0
                try:
                    as_of_now_total_return_c = output_as_of_now_total_return_sum_price[records[0]["group_id"]]
                except:
                    as_of_now_total_return_c = 0.0
                total_return = round((current_investment_value_c+as_of_now_total_return_c), 2)
                

                result_c.append({
                    # "group_id": group+' '+hour,
                    "no_of_days": days_diff_no_of_days_c,
                    "no_of_weeks": no_of_weeks_c,
                    "current_investment_value": current_investment_value_c,
                    "realize_value": as_of_now_total_return_c,
                    "total_return": total_return,
                    "id": current_index_c
                })

                current_index_c = current_index_c+1

    return result, result_c

def CurrentDataMerge(data):
    merged = []

    for item in data:
        # process left_data
        for row in item["left_data"]:
            new_row = row.copy()
            new_row["transaction_date_raw"] = row["transaction_date"] 
            new_row["transaction_date"] =  row["transaction_date"] + " L"
            merged.append(new_row)

        # process right_data
        for row in item["right_data"]:
            new_row = row.copy()
            new_row["transaction_date_raw"] = row["transaction_date"]
            new_row["transaction_date"] = row["transaction_date"] + " R"
            merged.append(new_row)

    # sort by transaction_date
    merged.sort(
        key=lambda x: datetime.fromisoformat(
            x["transaction_date_raw"].replace("Z", "+00:00")
        ),
        reverse=True
    )

    # optional: remove helper field
    for r in merged:
        r.pop("transaction_date_raw")


    # auto-generate serial id
    for i, row in enumerate(merged, start=1):
        row["id"] = i

    return merged

def StockStrategy1AllDataAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData1 = generate_hierarchy_rows(array_data, 'i')
        # print("4395 compareData1", compareData1)
        fileName2 = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = generate_hierarchy_rows(array_data2, 't')
        # print("4401 compareData2", compareData2)
        # merge_data = compareData1 + compareData2
        merge_data_summary_data1, as_of_now_total_return_sum_price = merge_by_hierarchy(compareData1, compareData2)
        # print("4448 merge_data_summary_data1", merge_data_summary_data1)
        # print("4449 as_of_now_total_return_sum_price", as_of_now_total_return_sum_price)

        summary_data2, gross_total = merge_lists(array_data, array_data2)
        # print("4552 summary_data2", summary_data2)
        # print("4553 gross_total", gross_total)
        # print("4405 merge_data", merge_data)
        # print("4352 compareData", compareData)
        # return compareData  
        fileName3 = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']  
        CurrentDataPointValue = CurrentDataMerge(array_data3)

        detail_calculation, current_detail_calculation = detail_result_calculation(array_data, array_data2, array_data3)
        # print("4786 detail_calculation", detail_calculation)
        # print("4787 current_detail_calculation", current_detail_calculation)


        return merge_data_summary_data1, summary_data2, detail_calculation, CurrentDataPointValue, current_detail_calculation            
    except Exception as error:
        return [], [], [], [], []

def SPXStrategyAllDataAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData1 = generate_hierarchy_rows_spx(array_data, 'i')
        fileName2 = main_media_url+f'/media/upload_file/investing/json/spx_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = generate_hierarchy_rows_spx(array_data2, 't')
        
        
        
        fileName3 = main_media_url+f'/media/upload_file/investing/json/spx_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']  
        # CurrentDataPointValue = CurrentDataMerge(array_data3)
        CurrentDataPointValue = 0
        # print("5943")
        merge_data_summary_data1, as_of_now_total_return_sum_price, spx_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_spx(compareData1, compareData2, array_data3)
        # print("5659 merge_data_summary_data1", merge_data_summary_data1)
        # print("5659 short_term_sum, long_term_sum", short_term_sum, long_term_sum)
        summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_spx(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)

        # detail_calculation, current_detail_calculation = detail_result_calculation_spx(array_data, array_data2, array_data3)
      
        # return merge_data_summary_data1, summary_data2, detail_calculation, CurrentDataPointValue, current_detail_calculation, spx_chart_data            
        return merge_data_summary_data1, summary_data2, CurrentDataPointValue, current_detail_calculation, spx_chart_data, history_section           
    except Exception as error:
        return [], [], [], [], [], []

def IWMStrategyAllDataAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/iwm_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData1 = generate_hierarchy_rows_iwm(array_data, 'i')
        fileName2 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = generate_hierarchy_rows_iwm(array_data2, 't')
        
        
        
        fileName3 = main_media_url+f'/media/upload_file/investing/json/iwm_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']  
        # CurrentDataPointValue = CurrentDataMerge(array_data3)
        CurrentDataPointValue = 0
        # print("5943")
        merge_data_summary_data1, as_of_now_total_return_sum_price, iwm_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_iwm(compareData1, compareData2, array_data3)
        # print("5659 merge_data_summary_data1", merge_data_summary_data1)
        # print("5659 short_term_sum, long_term_sum", short_term_sum, long_term_sum)
        summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_iwm(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)

        # detail_calculation, current_detail_calculation = detail_result_calculation_spx(array_data, array_data2, array_data3)
      
        # return merge_data_summary_data1, summary_data2, detail_calculation, CurrentDataPointValue, current_detail_calculation, spx_chart_data            
        return merge_data_summary_data1, summary_data2, CurrentDataPointValue, current_detail_calculation, iwm_chart_data, history_section           
    except Exception as error:
        return [], [], [], [], [], []

def SPYStrategyAllDataAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spy_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData1 = generate_hierarchy_rows_spy(array_data, 'i')
        fileName2 = main_media_url+f'/media/upload_file/investing/json/spy_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = generate_hierarchy_rows_spy(array_data2, 't')
        
        
        
        fileName3 = main_media_url+f'/media/upload_file/investing/json/spy_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']  
        # CurrentDataPointValue = CurrentDataMerge(array_data3)
        CurrentDataPointValue = 0
        # print("5943")
        merge_data_summary_data1, as_of_now_total_return_sum_price, spy_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_spy(compareData1, compareData2, array_data3)
        # print("5659 merge_data_summary_data1", merge_data_summary_data1)
        # print("5659 short_term_sum, long_term_sum", short_term_sum, long_term_sum)
        summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_spy(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)

        # detail_calculation, current_detail_calculation = detail_result_calculation_spx(array_data, array_data2, array_data3)
      
        # return merge_data_summary_data1, summary_data2, detail_calculation, CurrentDataPointValue, current_detail_calculation, spx_chart_data            
        return merge_data_summary_data1, summary_data2, CurrentDataPointValue, current_detail_calculation, spy_chart_data, history_section           
    except Exception as error:
        return [], [], [], [], [], []


def QQQStrategyAllDataAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/qqq_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData1 = generate_hierarchy_rows_qqq(array_data, 'i')
        fileName2 = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_tran.json'
        f2 = open(fileName2)
        data2 = json.load(f2)
        array_data2 = data2['data']
        compareData2 = generate_hierarchy_rows_qqq(array_data2, 't')
        
        
        
        fileName3 = main_media_url+f'/media/upload_file/investing/json/qqq_strategy_current.json'
        f3 = open(fileName3)
        data3 = json.load(f3)
        array_data3 = data3['data']  
        # CurrentDataPointValue = CurrentDataMerge(array_data3)
        CurrentDataPointValue = 0
        # print("5943")
        merge_data_summary_data1, as_of_now_total_return_sum_price, qqq_chart_data, short_term_sum, long_term_sum = merge_by_hierarchy_qqq(compareData1, compareData2, array_data3)
       
        summary_data2, gross_total, current_detail_calculation, history_section = merge_lists_qqq(array_data, array_data2, array_data3, short_term_sum, long_term_sum, as_of_now_total_return_sum_price)

        # detail_calculation, current_detail_calculation = detail_result_calculation_spx(array_data, array_data2, array_data3)
      
        # return merge_data_summary_data1, summary_data2, detail_calculation, CurrentDataPointValue, current_detail_calculation, spx_chart_data            
        return merge_data_summary_data1, summary_data2, CurrentDataPointValue, current_detail_calculation, qqq_chart_data, history_section           
    except Exception as error:
        return [], [], [], [], [], []

def update_group_data(data, payload):
    # print("4360 payload", payload)
    for group in data:
        if group["group"] == payload["group_id"]:
            side_key = payload["added_side"]
            idx = payload["index"]
           
            # Ensure index exists
            if side_key in group and 0 <= idx < len(group[side_key]):
                group[side_key][idx].update({
                    "group_id": payload["group_id"],
                    "transaction_date": payload["transaction_date"],
                    "sym_id": payload["sym_id"],
                    "strike_point": payload["strike_point"],
                    "side": payload["side"],
                    "price": payload["price"],
                    "c_strike": payload["c_strike"],
                    "exp_date": payload["exp_date"],
                    "V_gap": payload["V_gap"],
                    "H_gap": payload["H_gap"],
                })
            else:
                print("Invalid index or side")
    # print("4380 data", data)
    return data

def update_group_data_spx(data, payload):
    for group in data:
        if group["group"] == payload["group_id"]:
            side_key = payload["added_side"]
            idx = payload["index"]
           
            # Ensure index exists
            if side_key in group and 0 <= idx < len(group[side_key]):
                group[side_key][idx].update({
                    "group_id": payload["group_id"],
                    "transaction_date": payload["transaction_date"],
                    "strike_point": payload["strike_point"],
                    "side": payload["side"],
                    "price": payload["price"],
                    "exp_date": payload["exp_date"],
                })
            else:
                print("Invalid index or side")
    return data


def StockStrategy1UpdateDataAPIFunction(update_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4390 array_data", array_data)
        compareData = update_group_data(array_data, update_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=compareData
            json.dump(file_data, file, indent=4)
        # print("4352 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def StockStrategy1UpdateDataTranAPIFunction(update_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4390 array_data", array_data)
        compareData = update_group_data(array_data, update_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=compareData
            json.dump(file_data, file, indent=4)
        # print("4352 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def StockStrategy1UpdateDataCurrentAPIFunction(update_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # print("4390 array_data", array_data)
        compareData = update_group_data(array_data, update_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=compareData
            json.dump(file_data, file, indent=4)
        # print("4352 compareData", compareData)
        return compareData              
    except Exception as error:
        return []

def SPXStrategyUpdateDataAPIFunction(update_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = update_group_data_spx(array_data, update_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=compareData
            json.dump(file_data, file, indent=4)
        return compareData              
    except Exception as error:
        return []

def SPXStrategyUpdateDataTranAPIFunction(update_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy_tran.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = update_group_data_spx(array_data, update_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=compareData
            json.dump(file_data, file, indent=4)
        return compareData              
    except Exception as error:
        return []

def SPXStrategyUpdateDataCurrentAPIFunction(update_data):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/spx_strategy_current.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        compareData = update_group_data_spx(array_data, update_data)
        file_data={}
        with open(fileName, 'w', encoding='utf-8') as file:
            file_data["data"]=compareData
            json.dump(file_data, file, indent=4)
        return compareData              
    except Exception as error:
        return []


def GETAllStrategyHistoryAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/all_strategy_history.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        all_data = []
        #Loop through keys and add "col"
        i=0
        for key in array_data:
            if key.endswith("_history_data"):
                col_name = key.replace("_history_data", "")  # spx, iwm, spy
                
                for item in array_data[key]:
                    item["id"] = i
                    item["col"] = col_name
                    all_data.append(item)
                    i=i+1
       
        return all_data
    except Exception as error:
        return []


def OrderOptionSpreedAPIFunction(username, password, direction, price, symbol, quantity, timeInForce, spread):
    try:
        # login_trade(username, password, days=1)
        # open_market()
        # legorder = rh.order_option_spread(
        #     direction=direction,
        #     price=price,
        #     symbol=symbol,
        #     quantity=quantity,
        #     timeInForce=timeInForce,
        #     spread=spread,
        # )
        # fileName = main_media_url+f'/media/upload_file/investing/json/order_option_spread.json'
        # f = open(fileName)
        # data = json.load(f)
        # array_data = data['data']
        # array_data.append(legorder)
        # all_history_data={}
        # json_data_file =  main_media_url+f'/media/upload_file/investing/json/order_option_spread.json'
        # with open(json_data_file, 'w', encoding='utf-8') as json_data_file1:
        #     all_history_data["data"]=array_data
        #     json.dump(all_history_data, json_data_file1, indent=4) 
        # return legorder
        return []
    except Exception as error:
        return []


def OrderBuyOptionLimitAPIFunction(username, password, positionEffect, creditOrDebit, price, symbol, quantity, expirationDate, strike, optionType, timeInForce):
    try:
        # login_trade(username, password, days=1)
        # open_market()
        # outorder_info = rh.orders.order_buy_option_limit(
        #     positionEffect=positionEffect,
        #     creditOrDebit=creditOrDebit,
        #     price=price,
        #     symbol=symbol,
        #     quantity=quantity,
        #     expirationDate=expirationDate, 
        #     strike=strike,
        #     optionType=optionType,
        #     timeInForce=timeInForce 
        # )
        # fileName = main_media_url+f'/media/upload_file/investing/json/order_buy_option_limit.json'
        # f = open(fileName)
        # data = json.load(f)
        # array_data = data['data']
        # array_data.append(outorder_info)
        # all_history_data={}
        # json_data_file =  main_media_url+f'/media/upload_file/investing/json/order_buy_option_limit.json'
        # with open(json_data_file, 'w', encoding='utf-8') as json_data_file1:
        #     all_history_data["data"]=array_data
        #     json.dump(all_history_data, json_data_file1, indent=4) 
        # return outorder_info
        return []
    except Exception as error:
        return []

def GETOrderOptionSpreadAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/order_option_spread.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # Get today's date in 'YYYY-MM-DD' format
        today_str = datetime.utcnow().strftime('%Y-%m-%d')  # Use .date() if local time needed
        # Filter data where created_at matches today
        filtered_data =  [
            item for item in array_data
            if "created_at" in item and item["created_at"].startswith(today_str)
        ]
        return filtered_data
    except Exception as error:
        return []


def GETOrderBuyOptionLimitAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/order_buy_option_limit.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        # Get today's date in 'YYYY-MM-DD' format
        today_str = datetime.utcnow().strftime('%Y-%m-%d')  # Use .date() if local time needed
        # Filter data where created_at matches today
        filtered_data =  [
            item for item in array_data
            if "created_at" in item and item["created_at"].startswith(today_str)
        ]
        return filtered_data
    except Exception as error:
        return []


    
def GETBalanceSimulationAPIFunction():
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/balance_simulation.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        Datalist = []
        for m in array_data:
            Datalist.append({
                'name': m['name'],
                'user_email': m['user_email']
            })    
        return Datalist              
    except Exception as error:
        return []


def BalanceSimulationJsonFunction(name, starting_point, starting_vlaue, left_side, right_side, all_starting_tabular_data, user_email):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/balance_simulation.json'
        # ChangeLogFunction(folder_path=f'/media/upload_file/investing/json/message.json', api_url=main_url+f'/media/upload_file/investing/json/message.json')
        curdate, curdatestamp, curdatetime, curdatetimestamp, curdate5, curtimestamp5, curdate_5, curtimestamp_5 = dtm()
        if os.path.isfile(fileName):
            f = open(fileName)
            data = json.load(f)
            array_data = data['data']
            compareData = [x for x in array_data if x['name'] == name and x['user_email'] == user_email ]
            if len(compareData)!=0:
                for j in range(len(array_data)):
                    if array_data[j]['user_email'] ==  user_email and array_data[j]['name'] ==  name:
                        array_data[j]['user_email'] = user_email
                        array_data[j]['name'] = name
                        array_data[j]['starting_point'] = starting_point
                        array_data[j]['starting_vlaue'] = starting_vlaue
                        array_data[j]['left_side'] = left_side
                        array_data[j]['right_side'] = right_side
                        array_data[j]['right_side'] = right_side
                        array_data[j]['all_starting_tabular_data'] = all_starting_tabular_data
                        array_data[j]['time'] = curdatetime
                        file_data={}
                        with open(fileName, 'w', encoding='utf-8') as file:
                            file_data["data"]=array_data
                            json.dump(file_data, file, indent=4)  

            else:
                new_data = {
                    "user_email": user_email,
                    "name": name,
                    "starting_point": starting_point,
                    "starting_vlaue": starting_vlaue,
                    "left_side": left_side,
                    "right_side": right_side,
                    "all_starting_tabular_data": all_starting_tabular_data,
                    "time": curdatetime,
                }
                write_json(new_data, fileName, "data")
        return True
    except Exception as err:
        return False


# def StockStrategy1JsonFunction(user_id, group_l, data_l, group_r, data_r):
#     try:
#         fileName = main_media_url+f'/media/upload_file/investing/json/stock_strategy1.json'
#         curdate, curdatestamp, curdatetime, curdatetimestamp, curdate5, curtimestamp5, curdate_5, curtimestamp_5 = dtm()
#         if os.path.isfile(fileName):
#             f = open(fileName)
#             data = json.load(f)
#             array_data = data['data']
#             compareDataLeft = [x for x in array_data if x['group_l'] == group_l ]
#             compareDataRight = [x for x in array_data if x['group_r'] == group_r ]
#             if len(compareDataLeft)!=0:
#                 for j in range(len(array_data)):
#                     if array_data[j]['group_l'] ==  group_l:
#                         array_data[j]['group_l'] = group_l
#                         array_data[j]['left_data']= left_data
#                         # array_data[j]['right_data'] = right_data
#                         array_data[j]['time'] = curdatetime
#                         file_data={}
#                         with open(fileName, 'w', encoding='utf-8') as file:
#                             file_data["data"]=array_data
#                             json.dump(file_data, file, indent=4)  
#                 return True, "Data Saved successfully."
#             if len(compareDataRight)!=0:
#                 for j in range(len(array_data)):
#                     if array_data[j]['user_id'] ==  user_id and array_data[j]['group_r'] ==  group_r:
#                         array_data[j]['user_id'] = user_id
#                         array_data[j]['group_r'] = group_r
#                         # array_data[j]['left_data'].append(left_data)
#                         # array_data[j]['right_data'] = right_data
#                         array_data[j]['time'] = curdatetime
#                         file_data={}
#                         with open(fileName, 'w', encoding='utf-8') as file:
#                             file_data["data"]=array_data
#                             json.dump(file_data, file, indent=4)  
#                 return True, "Data Saved successfully."
#             #     return False, "Groupname already created.Please create another groupname."
#             # elif len(compareDataRight)!=0:
#             #     return False, "Groupname already created.Please create another groupname."
#             else:
#                 new_data = {
#                     "user_id": user_id,
#                     "group_l": group_l,
#                     "group_r": group_r,
#                     "left_data": data_l,
#                     "right_data": data_r,
#                     "time": curdatetime,
#                 }
#                 write_json(new_data, fileName, "data")
#         return True, "Data Saved successfully."
#     except Exception as err:
#         return False, f"Something wrong or {err}"

def StockStrategy1JsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/stock_strategy1.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def StockStrategy1TranAPIJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/stock_strategy1_tran.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def StockStrategy1CurrentAPIJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/stock_strategy1_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def SPXStrategyJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spx_strategy.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def SPXStrategyTranAPIJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spx_strategy_tran.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

# def SPXStrategyCurrentAPIJsonFunction(group_l, data_l, group_r, data_r):
#     try:
#         fileName = os.path.join(
#             main_media_url,
#             "media/upload_file/investing/json/spx_strategy_current.json"
#         )

#         (
#             curdate, curdatestamp, curdatetime,
#             curdatetimestamp, curdate5,
#             curtimestamp5, curdate_5,
#             curtimestamp_5
#         ) = dtm()

#         # Load existing data or initialize
#         if os.path.isfile(fileName):
#             with open(fileName, "r", encoding="utf-8") as f:
#                 file_json = json.load(f)
#                 array_data = file_json.get("data", [])
#         else:
#             array_data = []

#         updated = False

#         for item in array_data:
#             # Update LEFT group
#             if item["group"] == group_l:
#                 item.setdefault("left_data", []).extend(data_l)
#                 item["time"] = curdatetime
#                 updated = True

#             # Update RIGHT group
#             if item["group"] == group_r:
#                 item.setdefault("right_data", []).extend(data_r)
#                 item["time"] = curdatetime
#                 updated = True


#         # Create new entry if nothing updated
#         if not updated:
#             new_data = {
#                 "group": group_l if group_l != "" else group_r,
#                 "left_data": data_l,
#                 "right_data": data_r,
#                 "time": curdatetime,
#             }
#             array_data.append(new_data)

#         # Write back to file once
#         with open(fileName, "w", encoding="utf-8") as f:
#             json.dump({"data": array_data}, f, indent=4)

#         return True, "Group data save successfully."

#     except Exception as err:
#         return False, f"Something went wrong: {err}"

def SPXStrategyCurrentAPIJsonFunction(data):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spx_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def IWMStrategyJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/iwm_strategy.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def IWMStrategyTranAPIJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/iwm_strategy_tran.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def IWMStrategyCurrentAPIJsonFunction(data):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/iwm_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def IWMStrategyCurrentLiveAPIJsonFunction():
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/iwm_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # stock_point_price = IWM_Current_Data()
        # data = {
        #     "strike_point": str(stock_point_price),
        #     "price": "0",
        #     "exp_date": curdate
        # }
        data = {
            "strike_point": "0",
            "price": "0",
            "exp_date": curdate
        }

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def SPYStrategyJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spy_strategy.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def SPYStrategyTranAPIJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spy_strategy_tran.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def SPYStrategyCurrentAPIJsonFunction(data):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spy_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def SPYStrategyCurrentLiveAPIJsonFunction():
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/spy_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # stock_point_price = SPY_Current_Data()
        # data = {
        #     "strike_point": str(stock_point_price),
        #     "price": "0",
        #     "exp_date": curdate
        # }
        data = {
            "strike_point": "0",
            "price": "0",
            "exp_date": curdate
        }

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def QQQStrategyJsonFunction(group_l, data_l, group_r, data_r):
    try:
        print("10761", datetime.now())
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/qqq_strategy.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False
        if len(array_data) != 0:
            for item in array_data:
                # Update LEFT group
                if item["group"] == group_l:
                    item.setdefault("left_data", []).extend(data_l)
                    item["time"] = curdatetime
                    updated = True

                # Update RIGHT group
                if item["group"] == group_r:
                    item.setdefault("right_data", []).extend(data_r)
                    item["time"] = curdatetime
                    updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        print("10812", datetime.now())
        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def QQQStrategyTranAPIJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/qqq_strategy_tran.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def QQQStrategyCurrentAPIJsonFunction(data):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/qqq_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def QQQStrategyCurrentLiveAPIJsonFunction():
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/qqq_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # stock_point_price = QQQ_Current_Data()
        stock_point_price = 0
        data = {
            "strike_point": str(stock_point_price),
            "price": "0",
            "exp_date": curdate
        }

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"



# IWM symbol Robinhood Bot API start
import robin_stocks.robinhood as rh
import datetime as dt
import time
def login(days):
    time_logged_in = 60*60*24*days
    rh.login(
        username="pervez.cto@gmail.com",
        password="zane20060406",
        store_session=True
    )

def login_trade(username, password, days):
    time_logged_in = 60*60*24*days
    rh.login(
        username=username,
        password=password,
        store_session=True
    )
   

def logout():
    rh.logout()

def get_stocks():
    stocks = list()
    stocks.append('IWM')
    return(stocks)

def get_stocks_spy():
    stocks = list()
    stocks.append('SPY')
    return(stocks)

def get_stocks_qqq():
    stocks = list()
    stocks.append('QQQ')
    return(stocks)


def open_market(): 
    # market = False
    market = True
    time_now = dt.datetime.now().time()
    market_open = dt.time (9,30,8) # 9:38AM
    dt.time(9,30,8)
    market_close = dt.time (15,59,0) # 3:59PM
    if time_now > market_open and time_now < market_close: 
        market = True
    else:
        # print('### market is closed')
        pass
    return(market)


def IWM_Current_Data():
    login(days=1)
    stocks = get_stocks()
    # print('stocks: ', stocks)
    # while open_market():
    #     prices = rh.stocks.get_latest_price(stocks)
    #     print('prices:', prices)

    open_market()
    prices = rh.stocks.get_latest_price(stocks)
    print('prices:', prices)
    return int(round(float(prices[0]), 0))

def SPY_Current_Data():
    login(days=1)
    stocks = get_stocks_spy()
    open_market()
    prices = rh.stocks.get_latest_price(stocks)
    return int(round(float(prices[0]), 0))

def QQQ_Current_Data():
    login(days=1)
    stocks = get_stocks_qqq()
    open_market()
    prices = rh.stocks.get_latest_price(stocks)
    return int(round(float(prices[0]), 0))

# IWM symbol Robinhood Bot API end


def XSPStrategyJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/xsp_strategy.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def XSPStrategyTranAPIJsonFunction(group_l, data_l, group_r, data_r):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/xsp_strategy_tran.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False

        for item in array_data:
            # Update LEFT group
            if item["group"] == group_l:
                item.setdefault("left_data", []).extend(data_l)
                item["time"] = curdatetime
                updated = True

            # Update RIGHT group
            if item["group"] == group_r:
                item.setdefault("right_data", []).extend(data_r)
                item["time"] = curdatetime
                updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Group data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def XSPStrategyCurrentAPIJsonFunction(data):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/xsp_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def XSPStrategyCurrentLiveAPIJsonFunction():
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/xsp_strategy_current.json"
        )

        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        # stock_point_price = XSP_Current_Data()
        stock_point_price = 0
        data = {
            "strike_point": str(stock_point_price),
            "price": "0",
            "exp_date": curdate
        }

        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"



# IWM symbol Robinhood Bot API start
# import robin_stocks.robinhood as rh
# import datetime as dt
# import time
# def login(days):
#     time_logged_in = 60*60*24*days
#     rh.login(
#         username="pervez.cto@gmail.com",
#         password="zane20060406",
#         store_session=True
#     )

# def logout():
#     rh.logout()

def get_stocks_xsp():
    stocks = list()
    stocks.append('XSP')
    return(stocks)

def XSP_Current_Data():
    login(days=1)
    stocks = get_stocks_xsp()

    open_market()
    prices = rh.stocks.get_latest_price(stocks)
    print('prices:', prices)
    return int(round(float(prices[0]), 0))

# IWM symbol Robinhood Bot API end


def TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/"+json_file_name
        )


        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        updated = False
        if len(array_data) != 0:
            for item in array_data:
                # Update LEFT group
                if item["group"] == group_l:
                    item.setdefault("left_data", []).extend(data_l)
                    item["time"] = curdatetime
                    updated = True

                # Update RIGHT group
                if item["group"] == group_r:
                    item.setdefault("right_data", []).extend(data_r)
                    item["time"] = curdatetime
                    updated = True


        # Create new entry if nothing updated
        if not updated:
            new_data = {
                "group": group_l if group_l != "" else group_r,
                "left_data": data_l,
                "right_data": data_r,
                "time": curdatetime,
            }
            array_data.append(new_data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "Data Save Successfully"
    except Exception as error:
        return False, "Something Error"


def TradingInputCurrentDataInsertDynamicFunction(json_file_name, data):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/"+json_file_name
        )


        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                # array_data = file_json.get("data", [])
                array_data = []
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"

def TradingInputPredictionDataInsertDynamicFunction(json_file_name, data):
    try:
        fileName = os.path.join(
            main_media_url,
            "media/upload_file/investing/json/"+json_file_name
        )


        # Load existing data or initialize
        if os.path.isfile(fileName):
            with open(fileName, "r", encoding="utf-8") as f:
                file_json = json.load(f)
                array_data = file_json.get("data", [])
        else:
            array_data = []

        # Create new entry if nothing updated
        array_data.append(data)

        # Write back to file once
        with open(fileName, "w", encoding="utf-8") as f:
            json.dump({"data": array_data}, f, indent=4)

        return True, "data save successfully."

    except Exception as err:
        return False, f"Something went wrong: {err}"


def POSTInputTradingDataAPIFunction(trading_input_data):
    try:
        print("11270 trading_input_data", trading_input_data)
        print("11270 trading_input_data[0:1]", trading_input_data[0:1])
        print("11270 trading_input_data[0:1]", trading_input_data[1:2])
        print("11270 trading_input_data[2:4]", trading_input_data[2:5])
        print("11270 trading_input_data[5:8]", trading_input_data[5:8])
        print("11270 trading_input_data[9:9]", trading_input_data[8:9])
        print("11270 trading_input_data[10:12]", trading_input_data[9:13])
        (
            curdate, curdatestamp, curdatetime,
            curdatetimestamp, curdate5,
            curtimestamp5, curdate_5,
            curtimestamp_5
        ) = dtm()

        if trading_input_data[0:1].lower() != "c" and trading_input_data[0:1].lower() != "l" and trading_input_data[0:1].lower() != "r":

            if trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "-":
                json_file_name="spy_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "-":
                json_file_name="spy_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "+":
                json_file_name="spy_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "+":
                json_file_name="spy_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "-":
                json_file_name="spy_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "-":
                json_file_name="spy_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "+":
                json_file_name="spy_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spy" and trading_input_data[8:9] == "+":
                json_file_name="spy_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "-":
                json_file_name="qqq_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "-":
                json_file_name="qqq_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "+":
                json_file_name="qqq_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "+":
                json_file_name="qqq_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "-":
                json_file_name="qqq_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "-":
                json_file_name="qqq_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "+":
                json_file_name="qqq_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="qqq" and trading_input_data[8:9] == "+":
                json_file_name="qqq_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "-":
                json_file_name="iwm_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "-":
                json_file_name="iwm_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "+":
                json_file_name="iwm_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "+":
                json_file_name="iwm_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "-":
                json_file_name="iwm_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "-":
                json_file_name="iwm_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "+":
                json_file_name="iwm_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="iwm" and trading_input_data[8:9] == "+":
                json_file_name="iwm_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "-":
                json_file_name="spx_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "-":
                json_file_name="spx_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "+":
                json_file_name="spx_strategy.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif trading_input_data[0:1].lower() == "i" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "+":
                json_file_name="spx_strategy.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "-":
                json_file_name="spx_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "-":
                json_file_name="spx_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "-1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
                
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "l" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "+":
                json_file_name="spx_strategy_tran.json"
                group_l = "P-ORCM"
                group_r = ""
                data_l= [{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                data_r=[]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            elif  trading_input_data[0:1].lower() == "t" and trading_input_data[1:2].lower() == "r" and trading_input_data[2:5].lower() =="spx" and trading_input_data[8:9] == "+":
                json_file_name="spx_strategy_tran.json"
                group_l = ""
                group_r = "P-ORCM"
                data_l= []
                data_r=[{
                    "group_id": "P-ORCM",
                    "transaction_date": curdatetime,
                    "strike_point": trading_input_data[5:8],
                    "side": "1",
                    "price": trading_input_data[9:13],
                    "exp_date": curdate
                }]
                return TradingInputInsertDynamicFunction(json_file_name, group_l, group_r, data_l, data_r, curdatetime)
            
            else:
                return False, f"Something went wrong" 
        elif trading_input_data[0:1].lower() == "l" or trading_input_data[0:1].lower() == "r":
            if  trading_input_data[0:1].lower() == "l" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="spy":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            
            elif  trading_input_data[0:1].lower() == "r" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="spy":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            elif  trading_input_data[0:1].lower() == "l" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="spx":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            
            elif  trading_input_data[0:1].lower() == "r" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="spx":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            elif  trading_input_data[0:1].lower() == "l" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="iwm":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            
            elif  trading_input_data[0:1].lower() == "r" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="iwm":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            elif  trading_input_data[0:1].lower() == "l" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="qqq":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            
            elif  trading_input_data[0:1].lower() == "r" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="qqq":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            elif  trading_input_data[0:1].lower() == "l" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="mes":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)
            
            elif  trading_input_data[0:1].lower() == "r" and trading_input_data[1:2].lower() =="s" and trading_input_data[2:5].lower() =="mes":
                json_file_name="prediction.json"
                data= {
                    "date": curdate,
                    "symbol": trading_input_data[2:5].upper(),
                    "strike_point": trading_input_data[5:8],
                    "side": trading_input_data[0:1].upper()
                }
                return TradingInputPredictionDataInsertDynamicFunction(json_file_name, data)

        else:
            if  trading_input_data[0:1].lower() == "c" and trading_input_data[1:4].lower() =="spy":
                json_file_name="spy_strategy_current.json"
                data= {
                    "strike_point": trading_input_data[4:7],
                    "price": "0",
                    "exp_date": curdate
                }
                
                return TradingInputCurrentDataInsertDynamicFunction(json_file_name, data)
            elif  trading_input_data[0:1].lower() == "c" and trading_input_data[1:4].lower() =="qqq":
                json_file_name="qqq_strategy_current.json"
                data= {
                    "strike_point": trading_input_data[4:7],
                    "price": "0",
                    "exp_date": curdate
                }
                
                return TradingInputCurrentDataInsertDynamicFunction(json_file_name, data)
            elif  trading_input_data[0:1].lower() == "c" and trading_input_data[1:4].lower() =="iwm":
                json_file_name="iwm_strategy_current.json"
                data= {
                    "strike_point": trading_input_data[4:7],
                    "price": "0",
                    "exp_date": curdate
                }
                
                return TradingInputCurrentDataInsertDynamicFunction(json_file_name, data)
            elif  trading_input_data[0:1].lower() == "c" and trading_input_data[1:4].lower() =="spx":
                json_file_name="spx_strategy_current.json"
                data= {
                    "strike_point": trading_input_data[4:7],
                    "price": "0",
                    "exp_date": curdate
                }
                
                return TradingInputCurrentDataInsertDynamicFunction(json_file_name, data)

            else:
                return False, f"Something went wrong" 

    except Exception as err:
        return False, f"Something went wrong: {err}"



def SendInboundMessageFunction(message_id, email, subject, message):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/message.json'
        # ChangeLogFunction(folder_path=f'/media/upload_file/investing/json/message.json', api_url=main_url+f'/media/upload_file/investing/json/message.json')
        curdate, curdatestamp, curdatetime, curdatetimestamp, curdate5, curtimestamp5, curdate_5, curtimestamp_5 = dtm()
        if os.path.isfile(fileName):
            f = open(fileName)
            data = json.load(f)
            array_data = data['data']
            for i in range(len(array_data)):
                for key in array_data[i].keys():
                    if key == 'message_id':
                        if array_data[i][key] == message_id:
                            new_data = {
                                "email": email,
                                "subject": subject,
                                "message": message,
                                "is_read": 'False',
                                "time": curdatetime,
                            }
                            array_data[i]['inbound'].append(new_data)
                            file_data={}
                            with open(fileName, 'w', encoding='utf-8') as file:
                                file_data["data"]=array_data
                                json.dump(file_data, file, indent=4) 
        return True

    except Exception as err:
        return False

def SendOutboundMessageFunction(message_id, email, message):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/message.json'
        # ChangeLogFunction(folder_path=f'/media/upload_file/investing/json/message.json', api_url=main_url+f'/media/upload_file/investing/json/message.json')
        curdate, curdatestamp, curdatetime, curdatetimestamp, curdate5, curtimestamp5, curdate_5, curtimestamp_5 = dtm()
        if os.path.isfile(fileName):
            f = open(fileName)
            data = json.load(f)
            array_data = data['data']
            for i in range(len(array_data)):
                for key in array_data[i].keys():
                    if key == 'message_id':
                        if array_data[i][key] == message_id:
                            new_data = {
                                "email": email,
                                "message": message,
                                "time": curdatetime,
                            }
                            array_data[i]['outbound'].append(new_data)
                            file_data={}
                            with open(fileName, 'w', encoding='utf-8') as file:
                                file_data["data"]=array_data
                                json.dump(file_data, file, indent=4) 
                                
        return True
    except Exception as err:
        return False
    

def UpdateMessageAPIFunction(message_id):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/message.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        unread_data = []
        for i in range(len(array_data)):
            for key in array_data[i].keys():
                if key == 'message_id':
                    if array_data[i][key] == message_id:
                        compareValue = [x for x in array_data[i]['inbound'] if x['is_read'] == 'False']
                        if len(compareValue)!=0:
                            for j in range(len(array_data[i]['inbound'])):
                                if array_data[i]['inbound'][j]['is_read'] ==  'False':
                                    array_data[i]['inbound'][j]['email'] = array_data[i]['inbound'][j]['email']
                                    array_data[i]['inbound'][j]['subject'] = array_data[i]['inbound'][j]['subject']
                                    array_data[i]['inbound'][j]['message'] = array_data[i]['inbound'][j]['message']
                                    array_data[i]['inbound'][j]['is_read'] = "True"
                                    array_data[i]['inbound'][j]['time'] = array_data[i]['inbound'][j]['time']
                                    file_data={}
                                    with open(fileName, 'w', encoding='utf-8') as file:
                                        file_data["data"]=array_data
                                        json.dump(file_data, file, indent=4)  
                                
        return True
    except Exception as err:
        return False
    
def GetMessageAPIFunction(email):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/message.json'
        f = open(fileName)
        data = json.load(f)
        array_data = data['data']
        unread_data = []
        for d in array_data:
            inbound_data = [x for x in d['inbound'] if x['email'] == email and x['is_read'] == 'False']
            if len(inbound_data) != 0:
                unread_data.append(d)            
        return unread_data
    except Exception as err:
        return []

def SendMessageFunction(email, subject, message):
    try:
        fileName = main_media_url+f'/media/upload_file/investing/json/message.json'
        # ChangeLogFunction(folder_path=f'/media/upload_file/investing/json/message.json', api_url=main_url+f'/media/upload_file/investing/json/message.json')
        curdate, curdatestamp, curdatetime, curdatetimestamp, curdate5, curtimestamp5, curdate_5, curtimestamp_5 = dtm()
        if os.path.isfile(fileName):
           
            new_data = {
                "message_id": str(generate_unique_random_number()),
                "inbound":[
                    {
                        "email": email,
                        "subject": subject,
                        "message": message,
                        "is_read": 'False',
                        "time": curdatetime,
                    }
                ],
                "outbound":[]
            }
            write_json(new_data, fileName, "data")
        return True
    except Exception as err:
        return False
    
def GETDAPIFunction():
    try:
        api_name_value = Table_data_info.objects.filter(table_id=1)
        items = DynamicTableData(api_name_value)
        return items
    except Exception as err:
        return []
    

def ThreePointerD3MinpCalculationAPIFunction(starting_point, starting_value, daygap, first_run, value_range_list2, input_p, d1_point0, d1_point1, d2_point2):
    try:
        fileNameRule = main_media_url+f'/media/upload_file/investing/json/rule.json'
        if os.path.isfile(fileNameRule):
            fr = open(fileNameRule)
            rule_data = json.load(fr)
            dfList = []
            SumList=[]
            count=0

            if first_run == "YES" or first_run == "Yes" or first_run == "yes":  
                file_name1 =  main_media_url+'/media/upload_file/investing/xlsx/summay_data_file.xlsx'
                file_name2 = main_media_url+'/media/upload_file/investing/xlsx/raw_data_file.xlsx'
                sum_max_df1 = pd.read_excel(file_name1)
                try:
                    exist_data = sum_max_df1['first_run'].iloc[0]
                    if exist_data == "YES" or exist_data == "Yes" or exist_data == "yes":
                        empty_df = pd.DataFrame()
                        empty_df.to_excel(file_name1, index=False)
                        empty_df.to_excel(file_name2, index=False)
                except:
                    empty_df = pd.DataFrame()
                    empty_df.to_excel(file_name1, index=False)
                    empty_df.to_excel(file_name2, index=False)

            minp_data= PointerCalculationd3Minp(starting_point, starting_value, rule_data, value_range_list2, dfList, count, SumList, daygap, first_run, input_p, d1_point0,  d1_point1, d2_point2)
            return minp_data
        return []
    except Exception as err:
        return []
    
def MainPointerCalculationAPIFunction(starting_point, starting_value, daygap, value_range_list2):
    try:
        fileNameRule = main_media_url+f'/media/upload_file/investing/json/rule.json'
        fileNameRuleX = main_media_url+f'/media/upload_file/investing/json/rulex.json'
        fileNameRuleY = main_media_url+f'/media/upload_file/investing/json/ruley.json'

        if os.path.isfile(fileNameRule) and os.path.isfile(fileNameRuleX) and os.path.isfile(fileNameRuleY):
            fr = open(fileNameRule)
            rule_data = json.load(fr)
            frx = open(fileNameRuleX)
            rule_data_x = json.load(frx)
            fry = open(fileNameRuleY)
            rule_data_y = json.load(fry)

            SumList=[]
            file_name1 =  main_media_url+'/media/upload_file/investing/xlsx/summay_data_file2.xlsx'
            empty_df = pd.DataFrame()
            empty_df.to_excel(file_name1, index=False)

            main_data, summary_data, summary_data2,  range_point = MainPointerCalculation(starting_point, starting_value, rule_data, rule_data_x, rule_data_y, value_range_list2, SumList, daygap)
            return main_data, summary_data, summary_data2,  range_point
        return [], [], [], []
    except Exception as err:
        return [], [], [], []
    
def ThreePointerD3CalculationAPIFunction(starting_point, starting_value, daygap, first_run, value_range_list2, input_p, d1_point0, d1_point1, d2_point2, minp_value):
    try:
        fileNameRule = main_media_url+f'/media/upload_file/investing/json/rule.json'
        if os.path.isfile(fileNameRule):
            fr = open(fileNameRule)
            rule_data = json.load(fr)
            dfList = []
            SumList=[]
            count=0

            if first_run == "YES" or first_run == "Yes" or first_run == "yes":  
                file_name1 =  main_media_url+'/media/upload_file/investing/xlsx/summay_data_file.xlsx'
                file_name2 = main_media_url+'/media/upload_file/investing/xlsx/raw_data_file.xlsx'
               
                sum_max_df1 = pd.read_excel(file_name1)
                try:
                    exist_data = sum_max_df1['first_run'].iloc[0]
                    if exist_data == "YES" or exist_data == "Yes" or exist_data == "yes":
                        empty_df = pd.DataFrame()
                        empty_df.to_excel(file_name1, index=False)
                        empty_df.to_excel(file_name2, index=False)
                except:
                    empty_df = pd.DataFrame()
                    empty_df.to_excel(file_name1, index=False)
                    empty_df.to_excel(file_name2, index=False)

            summary_data= PointerCalculationd3(starting_point, starting_value, rule_data, value_range_list2, dfList, count, SumList, daygap, first_run, input_p, d1_point0,  d1_point1, d2_point2, minp_value)
            return summary_data
        return []
    except Exception as err:
        return []



def getTableDataRefIdInfoUpdateFunction(data):
    try:
        table_id = data['table_id']
        table_col_id = data['table_col_id']
        table_ref_id = data['table_ref_id']
        print("4398 table_ref_id", table_ref_id)
        user_id = data['user_id']
        if user_id !="0":
            startTime = CurrentTimeFunc()
            APICALLFUNCTION('get_table_data_ref_id_info_update', 'null')
            if table_id and table_col_id==0 and table_ref_id=="0":
                data = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': user_id,
                    'user_db': user_id
                })
                   
                    
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))
                print("4452 DynamicTableData(data)", DynamicTableData(data))
                return DynamicTableData(data), True, f"success"
            
            if table_id and table_col_id==0 and table_ref_id!="0":
                data = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': table_ref_id,
                    'tab_rel_id': None,
                    'user_id': user_id,
                    'user_db': user_id
                })
                    
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))
                return DynamicTableData(data), True, f"success"
                
            if table_id and table_col_id and table_ref_id=="0":
                data = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': table_col_id,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': user_id,
                    'user_db': user_id
                })
                    
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))
                return DynamicTableData(data), True, f"success"
                        
            data = getFilterData({
                'table_data_id': None,
                'table_id': table_id,
                'table_col_id': table_col_id,
                'column_name': None,
                'column_data': None,
                'col_data_type': None,
                'table_ref_id': table_ref_id,
                'tab_rel_id': None,
                'user_id': user_id,
                'user_db': user_id
            })

                    
            endTime = CurrentTimeFunc()
            loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
            value_count = ValueCountFunc(data)
            DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))    
            return DynamicTableData(data), True, f"success"
            
        elif user_id == "0":
            startTime = CurrentTimeFunc()
            APICALLFUNCTION('get_table_data_ref_id_info_update', 'null')
            if table_id and table_col_id==0 and table_ref_id=="0":
                data = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': None,
                    'user_db': None
                })

                   
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))
                        
                return DynamicTableData(data), True, f"success"

            if table_id and table_col_id==0 and table_ref_id!="0":
                data = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': None,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': table_ref_id,
                    'tab_rel_id': None,
                    'user_id': None,
                    'user_db': None
                })
                   
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))
                return DynamicTableData(data), True, f"success"
                
            if table_id and table_col_id and table_ref_id=="0":
                data = getFilterData({
                    'table_data_id': None,
                    'table_id': table_id,
                    'table_col_id': table_col_id,
                    'column_name': None,
                    'column_data': None,
                    'col_data_type': None,
                    'table_ref_id': None,
                    'tab_rel_id': None,
                    'user_id': None,
                    'user_db': None
                })
                   
                endTime = CurrentTimeFunc()
                loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
                value_count = ValueCountFunc(data)
                DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))
                return DynamicTableData(data), True, f"success"
                        
            data = getFilterData({
                'table_data_id': None,
                'table_id': table_id,
                'table_col_id': table_col_id,
                'column_name': None,
                'column_data': None,
                'col_data_type': None,
                'table_ref_id': table_ref_id,
                'tab_rel_id': None,
                'user_id': None,
                'user_db': None
            })
                 
            endTime = CurrentTimeFunc()
            loadTime = (datetime.strptime(endTime, '%Y-%m-%d %H:%M:%S.%f') - datetime.strptime(startTime, '%Y-%m-%d %H:%M:%S.%f')).total_seconds() / 60
            value_count = ValueCountFunc(data)
            DataFetch_Static("get_table_data_ref_id_info_update", "model data", value_count, round(loadTime, 6))    
            return DynamicTableData(data), True, f"success"
            
    except Exception as error:
        return [], False, f"Something wrong or {error}"


# ML Sentence Understanding API Logical part start

def MLSentenceUnderstandingAPIFunction(input_text):
    try:
        print("11681 MLSentenceUnderstandingAPIFunction")
        data, result, message =MLSentenceUnderstandingAPIFunctionLogic(input_text)
        print("11683 data, result, message",  data, result, message)
        return data, result, message

    except Exception as err:
        return [], False, f"No Data Found"

# ML Sentence Understanding API Logical part end