# -*- coding: utf-8 -*-
"""
Created on Wed Sep 10 22:28:28 2025

@author: erikv
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import yaml
from datetime import datetime

from finance_for_dummies.expenses import ExpensesReporter

def main():
    
    personal_yaml = 'ericdvet.yaml'
    with open(personal_yaml, 'r') as file:
        data = yaml.load(file, Loader=yaml.FullLoader)
    
    expenses_log_file_path = data['expenses_log_file_path']
    new_data_file_paths = data['new_data_file_paths']
    
    ER = ExpensesReporter(expenses_log_file_path)
    
    # for file_path in new_data_file_paths:
    #     ER.new_data(file_path)
        
    salary = data['salary']
    bonus = data['bonus']
    
    date_format = "%m/%d/%Y"
    if data['start_date'] != "None":
        start_date = datetime.strptime(data['start_date'], date_format)
    else:
        start_date = None
    if data['end_date'] != "None":
        end_date = datetime.strptime(data['end_date'], date_format)
    else:
        end_date = None
        
    ER.create_spending_report(salary=salary, bonus=bonus, 
                              start_date = start_date, end_date = end_date, 
                              visualize=True)
    ER.sort_and_save()
    
if __name__ == "__main__":
    main()