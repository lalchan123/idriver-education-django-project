import json
import os
import csv
import pandas as pd
import numpy as np
import requests
import yfinance as yf
from pandas_datareader import data as pdr
from multipledispatch import dispatch
import inspect
from functools import wraps

# Rest Framework Import
from rest_framework.decorators import api_view, permission_classes
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAdminUser, AllowAny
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

# global function
from FunctionFolder.WrapperFunc import *
from FunctionFolder.LogicalPart import *

from accountapp.threePointerd3Minp import *
from accountapp.MainPointerCalculation import *

# def DynamicTableData(data):
#     try: 
#         # print("54 data", data)
#         sections = {}
#         items = []
#         refId = []

#         for k in data:
#             refId.append(k.table_ref_id)                       
#         refId = list(set(refId))
#         for m in refId:
#             for i in data:
#                 if i.table_ref_id==m:
#                     sections[i.column_name]=i.column_data
#                     sections['table_ref_id']=i.table_ref_id
#                     sections['table_id']=i.table_id
#                     sections['id']=i.table_data_id
#                     sections['tab_rel_id']=i.tab_rel_id
#                     sections['user_id']=i.user_id
#             if sections != "":
#                 items.append(sections)   
#                 sections = {}
#                 refId=[] 

#         return items      
#     except Exception as error:
#         return []

# def DynamicColumnData(data):
#     try:
#         ColumnKey = []
#         for key, value in data.items():
#             if key=='table_id' or key =='table_ref_id' or key == 'id' or key =='tab_rel_id':
#                 pass
#             elif key=='Status':
#                 ColumnKey.append({
#                     'key': key,
#                     'name': key,
#                 })
#             else:
#                 ColumnKey.append({
#                     'key': key,
#                     'name': key,
#                 })
#         ColumnKey.append({
#             'key': 'Action',
#             'name': 'Action',
#         })        
#         return ColumnKey
    
#     except Exception as err:
#         return []

# def DatabaseSetUpFunction(userId):
#     try:
#         print("93")
#         db=1
#         db_set_up_data = Table_data_info.objects.filter(table_id=620, user_id=userId)
#         main_data = DynamicTableData(db_set_up_data)
#         print("97 main_data", main_data)
#         for item in main_data:
#             print("99 item", item)
#             if item['ConfKey'].lower() == "db":
#                 print("101 int(item['ConfValue'])", int(item['ConfValue']))
#                 db=int(item['ConfValue'])
#         print("101 db", db)        
#         return db
#     except Exception as error:
#         print("104 error", error)
#         return 1

def enforce_param_names(func):
    @wraps(func)  # This keeps the original function signature
    def wrapper(*args, **kwargs):
        param_names = list(inspect.signature(func).parameters.keys())
        if kwargs:
            if set(kwargs.keys()) != set(param_names):
                raise TypeError(f"Parameter names must be exactly {param_names}")
            # Convert kwargs to positional args in correct order
            args = [kwargs[name] for name in param_names]
        return func(*args)
    return wrapper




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

def excuteCreateData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_id'])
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
        db = DatabaseSetUpFunction(paramList['user_id'])
    except:
        db = 1

    functionCallUpdateData = globals()[f"UpdateData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallUpdateData, **paramList)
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
        db = DatabaseSetUpFunction(paramList['user_id'])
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
    return Table_data_info.objects.filter(**filters).order_by('-table_ref_id')


def FilterData2(paramList):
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
    return Table_data_info2.objects.filter(**filters).order_by('-table_ref_id')

def getFilterData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_id'])
    except:
        db = 1

    functionCallFilterData = globals()[f"FilterData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallFilterData, **paramList) 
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
        db = DatabaseSetUpFunction(paramList['user_id'])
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
        db = DatabaseSetUpFunction(paramList['user_id'])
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
        db = DatabaseSetUpFunction(paramList['user_id'])
    except:
        db = 1

    functionCallFirstCheckFilterData = globals()[f"FirstCheckFilterData{db}"]      
    def call_func(func, *args, **kwargs):
        return func(*args, **kwargs) 
    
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
        db = DatabaseSetUpFunction(paramList['user_id'])
    except:
        db = 1

    functionCallFilterDataTableColInfo = globals()[f"FilterDataTableColInfo{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallFilterDataTableColInfo, **paramList)   

    return functionCallFilterDataTableColInfo(paramList)      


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

# def DeleteData1(table_name, user_id):  
#     try:
#         table_dtl = Table_info_dtl.objects.get(table_name=table_name, user_id=user_id)
#         table_col_info = Table_col_info.objects.filter(table_id=table_dtl.table_id)
#         table_data_info = Table_data_info.objects.filter(table_id=table_dtl.table_id)
#         if table_col_info.count() == 0 and table_data_info.count() == 0:
#             table_dtl.delete()
#             return True
#         else:
#             return False
#     except:
#         return False 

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

# def DeleteData2(table_name, user_id):  
#     try:
#         table_dtl = Table_info_dtl2.objects.get(table_name=table_name, user_id=user_id)
#         table_col_info = Table_col_info2.objects.filter(table_id=table_dtl.table_id)
#         table_data_info = Table_data_info2.objects.filter(table_id=table_dtl.table_id)
#         if table_col_info.count() == 0 and table_data_info.count() == 0:
#             table_dtl.delete()
#             return True
#         else:
#             return False
#     except:
#         return False 



def excuteDeleteData(paramList):
    db = 1
    try:
        db = DatabaseSetUpFunction(paramList['user_id'])
    except:
        db = 1

    functionCallDeleteData = globals()[f"DeleteData{db}"]      
    # def call_func(func, *args, **kwargs):
    #     return func(*args, **kwargs) 
    
    # return call_func(functionCallDeleteData, **paramList) 
    return functionCallDeleteData(paramList)



# def GetJsonData1(user_id):
#     fileName = main_media_url+'/media/upload_file/user_data/table_info_dtl.json'
#     table_data=[]
#     if os.path.isfile(fileName):
#         f = open(fileName)
#         data = json.load(f)
#         table_info_dtl = data['table_info_dtl']
#         table_data = [x for x in table_info_dtl if x['user_id'] == user_id]   
#     return table_data

# def GetJsonData1(user_id, userId):
#     try:
#         tableItem = []
#         tableSections = {}
#         columnItem = []
#         columnSections = {}

#         TableInfoDtlfileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl.json'
#         TableColInfofileName = main_media_url+f'/media/upload_file/user_data/table_col_info.json'

#         if os.path.isfile(TableInfoDtlfileName) and os.path.isfile(TableColInfofileName):
#             f = open(TableInfoDtlfileName)
#             json_data = json.load(f)
#             table_info_dtl_data = json_data['table_info_dtl']  

#             f1 = open(TableColInfofileName)
#             json_data1 = json.load(f1)
#             table_col_info_data = json_data1['table_col_info']

#             for tid in table_info_dtl_data:
#                 if tid['user_id'] == userId:
#                     tableSections['table']=tid['table_name']
#                     tableSections['id']=tid['table_id']
#                     tableSections['type']=tid['table_type']

#                     table_col_info_data_filter = [x for x in table_col_info_data if x['table_id'] == tid['table_id'] and tid['user_id'] == userId]
#                     for cdf in table_col_info_data_filter:
#                         columnSections['no']=cdf['table_col_id']
#                         columnSections['name']=cdf['column_name']
#                         if len(columnSections)!=0:
#                             columnItem.append(columnSections)
#                             columnSections={}
#                     tableSections['column']=columnItem       
#                     if len(tableSections)!=0:
#                         tableItem.append(tableSections)
#                         tableSections={}
#                         columnItem=[]
#             return True, tableItem 
#         return True, tableItem 
#     except:
#         return False, []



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

# 


# def excuteGetJsonData(paramList):
#     db = 1
#     try:
#         db = DatabaseSetUpFunction(paramList['user_id'])
#     except:
#         db = 1

#     functionCallGetJsonData = globals()[f"GetJsonData{db}"]      
#     def call_func(func, *args, **kwargs):
#         return func(*args, **kwargs) 
    
#     return call_func(functionCallGetJsonData, **paramList)  

          


def CreateJsonData(user_db, data):
    try:
        fileName = main_media_url+f'/media/upload_file/user_data/table_col_info{user_db}.json'
        TableInfoDtlfileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl{user_db}.json'
        ChangeLogFunction(folder_path=f'/media/upload_file/user_data/table_col_info{user_db}.json', api_url=main_url+f'/media/upload_file/user_data/table_col_info{user_db}.json')
        ChangeLogFunction(folder_path=f'/media/upload_file/user_data/table_info_dtl{user_db}.json', api_url=main_url+f'/media/upload_file/user_data/table_info_dtl{user_db}.json')

        if os.path.isfile(fileName) and os.path.isfile(TableInfoDtlfileName):
            f = open(TableInfoDtlfileName)
            json_data = json.load(f)
            table_info_dtl_data = json_data[f'table_info_dtl{user_db}']
                
            table_data_filter = [x for x in table_info_dtl_data if x['table_name'] == data['table_name'] and x['user_id'] == data['user_id']]
            for key, value in data['items'].items():
                f1= open(fileName)
                json_data1 = json.load(f1)
                table_col_info_data1 = json_data1[f'table_col_info{user_db}']
                if any(
                    x['table_id'] == table_data_filter[0]['table_id']
                    and x['table_col_id'] == key
                    and x['column_name'] == value
                    and x['user_id'] == data['user_id']
                    for x in table_col_info_data1
                ):
                    return False, 'Table column name already exists.'

                new_data = {
                    "id": len(table_col_info_data1)+1,
                    "table_id": table_data_filter[0]['table_id'],
                    "table_col_id": key,
                    "column_name": value,
                    "col_desc": value,
                    "col_data_type": "char",
                    "col_classi": "internal",
                    "col_visible": "True",
                    "user_id": data['user_id'],
                }
                write_json(new_data, fileName, f"table_col_info{user_db}")
            return True, "Json Table Column Created Successfully."
        return False, "Something Wrong!"    
    except:
        return False, "Something Wrong!" 

# def CreateJsonData2(data):
#     try:
#         fileName = main_media_url+f'/media/upload_file/user_data/table_col_info2.json'
#         TableInfoDtlfileName = main_media_url+f'/media/upload_file/user_data/table_info_dtl2.json'
#         ChangeLogFunction(folder_path=f'/media/upload_file/user_data/table_col_info2.json', api_url=main_url+f'/media/upload_file/user_data/table_col_info2.json')
#         ChangeLogFunction(folder_path=f'/media/upload_file/user_data/table_info_dtl2.json', api_url=main_url+f'/media/upload_file/user_data/table_info_dtl2.json')

#         if os.path.isfile(fileName) and os.path.isfile(TableInfoDtlfileName):
#             f = open(TableInfoDtlfileName)
#             json_data = json.load(f)
#             table_info_dtl_data = json_data['table_info_dtl2']
            
#             table_data_filter = [x for x in table_info_dtl_data if x['table_name'] == data['table_name'] and x['user_id'] == data['user_id']]

#             for key, value in data['items'].items():
#                 f1= open(fileName)
#                 json_data1 = json.load(f1)
#                 table_col_info_data1 = json_data1['table_col_info2']

#                 if any(
#                     x['table_id'] == table_data_filter[0]['table_id']
#                     and x['table_col_id'] == key
#                     and x['column_name'] == value
#                     and x['user_id'] == data['user_id']
#                     for x in table_col_info_data1
#                 ):
#                     return False, 'Table column name already exists.'

#                 new_data = {
#                     "id": len(table_col_info_data1)+1,
#                     "table_id": table_data_filter[0]['table_id'],
#                     "table_col_id": key,
#                     "column_name": value,
#                     "col_desc": value,
#                     "col_data_type": "char",
#                     "col_classi": "internal",
#                     "col_visible": "True",
#                     "user_id": data['user_id'],
#                 }
#                 write_json(new_data, fileName, "table_col_info2")
#             return True, "Json Table Column Created Successfully."
#         return False, "Something Wrong!"   
#     except:
#         return False, "Something Wrong!"       


# def excuteCreateJsonData(paramList):
#     db = 1
#     try:
#         db = DatabaseSetUpFunction(paramList['user_id'])
#     except:
#         db = 1

#     functionCallCreateJsonData = globals()[f"CreateJsonData{db}"]      
#     def call_func(func, *args, **kwargs):
#         return func(*args, **kwargs) 
    
#     return call_func(functionCallCreateJsonData, **paramList)   




def DynamicCall(funcName, paramList):
    if funcName == 'getCountFilterData':
        return getCountFilterData(paramList)  