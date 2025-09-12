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
from finance_for_dummies.savings import savings_flow_chart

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
    _, total_params, total_no_luxury_params = ER.create_spending_report(salary=salary, bonus=bonus, 
                                                                        start_date = start_date, end_date = end_date, 
                                                                        visualize=data['view_spending_report'])
    
    # Sort the expenses log by date before saving.
    ER.sort_and_save()
    
    if (data['view_spending_report']):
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
    
    if (data['view_investment_portfolio']):
        print('view_retirement_table')
        print('view_retirement_table')
    
    
    # Create investment portfolio for retirement
    holdings = data['holdings']
    IP = InvestmentPortfolio(holdings, conservative_flag=data['conservative_flag'])
    IP.retirement_portfolio(current_age, investment_per_year=data['investment_amount'], 
                            retirement_amount_needed=amount_needed,
                            withdrawal=withdrawal,
                            visualize=data['view_investment_portfolio'])
    if data['view_investment_portfolio']:
        print(f"Assuming annual withdrawals of ${withdrawal:.0f} at retirement")
    
    if (data['view_investment_portfolio']):
        print()
        print()
    
    # Create a flow chart for savings to answer "What to do with my money?"
    
    total_expenses = total_params['Monthly average']
    cash = sum(data['cash'])
    amount_401k_ytd = data['amount_401k_ytd']
    debts = data['debts']
    if debts is None:
        debts = []
    emergency_fund_months = data['emergency_fund_months']
    living_expenses = total_no_luxury_params['Monthly average']
    savings = sum(data['savings'])
    near_future_expenses = data['near_future_expenses']
    if near_future_expenses is None:
        near_future_expenses = []
    amount_hsa_ytd = data['amount_hsa_ytd']
    near_immediate_goals = data['near_immediate_goals']
    if near_immediate_goals is None:
        near_immediate_goals = []
    far_immediate_goals = data['far_immediate_goals']
    if far_immediate_goals is None:
        far_immediate_goals = []
    brokerage = sum(data['brokerage'])
    amount_ira_ytd = data['amount_ira_ytd']
    
    if data['view_savings_flow_chart']:
        savings_flow_chart(total_expenses, cash, salary, amount_401k_ytd, debts, 
                           emergency_fund_months, living_expenses, savings, 
                           near_future_expenses, amount_hsa_ytd, 
                           near_immediate_goals, far_immediate_goals, brokerage,
                           amount_ira_ytd, 
                           show_entire_chart=data['show_entire_chart'])
        print()
        print()
    
    total_financial_assets = cash + brokerage + savings
    for held in holdings:
        total_financial_assets += held[1]
    financial_liabilities = 0
    for debt in debts:
        financial_liabilities += debt[1]
        

    
    print(f"{'Total Financial Assets':30} ${total_financial_assets:.2f}")
    print(f"{'Total Financial Liabilities':30} ${financial_liabilities:.2f}")
    print("-")
    print(f"{'Net Worth':30} ${(total_financial_assets-financial_liabilities):.2f}")
    
if __name__ == "__main__":
    main()