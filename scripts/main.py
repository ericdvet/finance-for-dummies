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
from finance_for_dummies.retirement import retirement_planning
from finance_for_dummies.investments import InvestmentPortfolio

def main():
    
    personal_yaml = 'ericdvet.yaml'
    with open(personal_yaml, 'r') as file:
        data = yaml.load(file, Loader=yaml.FullLoader)
    
    expenses_log_file_path = data['expenses_log_file_path']
    new_data_file_paths = data['new_data_file_paths']
    
    salary = data['salary']
    bonus = data['bonus']
    current_age = data['current_age']
    
    date_format = "%m/%d/%Y"
    if data['start_date'] != "None":
        start_date = datetime.strptime(data['start_date'], date_format)
    else:
        start_date = None
    if data['end_date'] != "None":
        end_date = datetime.strptime(data['end_date'], date_format)
    else:
        end_date = None
    
    # Initialize the class
    ER = ExpensesReporter(expenses_log_file_path)
    
    # Update from all new files
    if data['new_data_exists']:
        for file_path in new_data_file_paths:
            ER.new_data(file_path)
    
    # Purge data with empty categories
    ER.purge()
    
    # Create and display spending report
    ER.create_spending_report(salary=salary, bonus=bonus, 
                              start_date = start_date, end_date = end_date, 
                              visualize=data['view_spending_report'])
    
    # Sort the expenses log by date before saving.
    ER.sort_and_save()
    
    print()
    print()
    
    # Get parameters relevant to retirement and visualize entire table
    retirement_dict = retirement_planning(salary=salary+bonus,
                                          current_age=current_age, 
                                          current_retirement_savings=10000,
                                          visualize=data['view_retirement_table'])
    amount_needed_monthly = retirement_dict['amount_needed_monthly']
    amount_needed = retirement_dict['amount_needed']
    withdrawal = retirement_dict['annual_retirement_income_needed']
    
    print()
    print()
    
    
    # Create investment portfolio for retirement
    holdings = data['holdings']
    IP = InvestmentPortfolio(holdings, conservative_flag=data['conservative_flag'])
    IP.retirement_portfolio(current_age, investment_per_year=data['investment_amount'], 
                            retirement_amount_needed=amount_needed,
                            withdrawal=withdrawal,
                            visualize=data['view_investment_portfolio'])
    if data['view_investment_portfolio']:
        print(f"Assuming annual withdrawals of ${withdrawal:.0f} at retirement")
    
if __name__ == "__main__":
    main()