# -*- coding: utf-8 -*-
"""
Created on Thu Sep 11 12:26:41 2025

@author: ericdvet
"""

import math

# Year-specific limits (2025)
# Update these each year as needed.
MAX_401K_EMPLOYEE = 23500       
MAX_ROTH_IRA = 7000             
HSA_LIMIT = 4300         # Single

# Job specific limits
FULL_MATCH_PERCENTAGE = 0.03

def main():
    
    total_expenses = 4316.96
    living_expenses = 2508.78
    
    cash = 4488.25
    savings = 5456.42
    brokerage = 6723.42
    
    salary = 120000
    
    percent_to_401k = 0
    amount_ira_ytd = 0
    percent_to_hsa = 0
    
    debts = [ # Debt name, debt amount, interest rate
        ["Car", 10000, 0.04]
        ]
    
    emergency_fund_months = 3
    
    near_future_expenses = [
        # ["Roomba", 1000)
         ]
    
    near_immediate_goals = [
        ["Roomba", 1000],
        ["Travel", 4000]
        ]
    
    far_immediate_goals = [
        ["House down payment", 300000]
        ]
    
    # ====
    
    savings_flow_chart(total_expenses, cash, salary, percent_to_401k, debts, 
                       emergency_fund_months, living_expenses, savings, 
                       near_future_expenses, percent_to_hsa, 
                       near_immediate_goals, far_immediate_goals, brokerage,
                       amount_ira_ytd,
                       show_entire_chart=True)
    
def savings_flow_chart(total_expenses : float, cash : float,
                       salary : float, percent_to_401k : float,
                       debts : list, emergency_fund_months : int,
                       living_expenses : float, savings : float,
                       near_future_expenses : list, percent_to_hsa: float,
                       near_immediate_goals : list, far_immediate_goals : list,
                       brokerage : float, amount_ira_ytd: float, 
                       show_entire_chart : bool = False):
    
    phase_bool = phase_1(total_expenses = total_expenses, 
                           cash = cash)
    if not show_entire_chart and not phase_bool:
        return
    
    phase_bool = phase_2(salary = salary, 
                          percent_to_401k=percent_to_401k)

    phase_bool, emergency_fund = phase_3(debts = debts,
                                           emergency_fund_months = emergency_fund_months,
                                           living_expenses = living_expenses,
                                           savings = savings, cash = cash)

    phase_bool = phase_4(amount_ira_ytd = amount_ira_ytd,
                           savings = savings, emergency_fund = emergency_fund,
                           near_future_expenses = near_future_expenses,
                           cash = cash)
    
    phase_bool = phase_5(salary = salary, percent_to_401k = percent_to_401k)
    
    phase_bool = phase_6(percent_to_hsa = percent_to_hsa, savings = savings,
                           emergency_fund = emergency_fund,
                           near_immediate_goals = near_immediate_goals,
                           far_immediate_goals = far_immediate_goals,
                           brokerage = brokerage, cash = cash,
                           salary = salary)
        
def phase_1(total_expenses : float, cash : float):
    """
    Phase 1: Build an emergency fund

    Parameters
    ----------
    total_expenses : float
        DESCRIPTION.
    cash : float
        DESCRIPTION.

    Returns
    -------
    bool
        DESCRIPTION.

    """
    
    # Small emergency fund
    total_expenses = math.ceil(total_expenses / 1000) * 1000
    savings_in_cash = total_expenses
    
    if cash < savings_in_cash:
        print(f"[1]\t Keep ${savings_in_cash:.2f} (+${savings_in_cash-cash:.2f}) in cash accounts")
        return False
    
    return True

def phase_2(salary : float, percent_to_401k):
    # Phase 2: Employer-sponsored matching funds
    full_match_requirement = salary * FULL_MATCH_PERCENTAGE
    current_contribution = percent_to_401k * salary
    
    # Contribute amount needed for full employer match to 401k
    if current_contribution < full_match_requirement:
        print(f"[2]\t Set 401k contribution to {FULL_MATCH_PERCENTAGE*100:.2f}%")
        return False
    
    return True

def phase_3(debts : list, emergency_fund_months : int, living_expenses : str,
            savings : float, cash : float):
    # Phase 3: Pay down high/moderate interest rates
    
    # Pay off any high interest debt (>10%)
    debt_flag = False
    for debt in debts:
        if debt[2] >= 0.1:
            print(f"[3]\t Pay debt '{debt[0]}' (${debt[1]:.2f})")
        debt_flag = True
        
    # Increase emergency fund to 3-6 months living expenses
    emergency_fund = emergency_fund_months * living_expenses
    emergency_fund = math.ceil(emergency_fund / 1000) * 1000 # Round to closest $1k
    
    if debt_flag == False:
        total_savings = savings+cash
        if total_savings < emergency_fund:
            print(f"[3]\t Keep ${emergency_fund:.2f} (+${emergency_fund-total_savings:.2f}) in a high-yield savings account")
            debt_flag = True
            
    # Pay off moderate interest debt
    for debt in debts:
        if debt[2] >= 0.04 and debt[2] < 0.1:
            print(f"[3]\t Pay debt '{debt[0]}' (${debt[1]:.2f})")
        debt_flag = True
    
    return not debt_flag, emergency_fund

def phase_4(amount_ira_ytd : float, savings : float,
            emergency_fund : float, near_future_expenses : list,
            cash : float):
    # Phase 4: Savings for retirement in an IRA and higher educational expenses
    
    return_flag = True
    
    # Max out Roth IRA
    roth_ira_max = MAX_ROTH_IRA
    if (amount_ira_ytd < roth_ira_max):
        print(f"[4]\t Transfer ${roth_ira_max-amount_ira_ytd:.2f} to Roth IRA")
        return_flag = False
        
    # Large, required purchases or personal investments in near future
    extra_savings = savings + cash - emergency_fund
    temp = '[4]'
    for expense in near_future_expenses:
        if extra_savings < expense[1]:
            print(f"{temp}\t Transfer ${expense[1]-extra_savings:.2f} to savings for {expense[0]}")
            temp = '   '
            return_flag = False
        else:
            print(f"{temp}\t Enough saved for '{expense[0]}'")
            temp = '   '
            
    return return_flag

def phase_5(salary : float, percent_to_401k : float, ):
    # Phase 5: Save more for retirement
    
    # Contribute 15% of pre-tax income for retirement
    contribution = 0.15 * salary
    current_contributions = percent_to_401k * salary + MAX_ROTH_IRA
    
    proposed_contribution_percent = (contribution - MAX_ROTH_IRA) / salary
    
    if current_contributions < contribution:
        print(f"[5]\t Set 401k contribution to {proposed_contribution_percent*100:.2f}%")
        return False
    
    return True
    
def phase_6(percent_to_hsa : float, savings : float, emergency_fund : float,
            near_immediate_goals : list, far_immediate_goals : list,
            brokerage : float, cash : float, salary : float):
    # Phase 6: Save for other goals & advanced methods
    
    return_flag = True
    
    # Max yearly HSA contributions
    if percent_to_hsa < HSA_LIMIT:
        print(f"[6]\t Set HSA contribution to {(HSA_LIMIT * 100 / salary):.2f}%")
        return_flag = False
        
    # Can add 529 later for kids
    
    # These two can be replaced if the goal instead is to retire early. 
    
    # Near immediate goals
    extra_savings = savings + cash - emergency_fund
    temp = '[6]'
    for goal in near_immediate_goals:
        if extra_savings < goal[1]:
            print(f"{temp}\t Transfer ${goal[1]-extra_savings:.2f} to savings for {goal[0]}")
            temp = '   '
            return_flag = False
        else:
            print(f"Enough saved for '{goal[0]}'")
            temp = '   '
    
    # Far immediate goals
    temp = '[6]'
    extra_savings = brokerage
    for goal in far_immediate_goals:
        if extra_savings < goal[1]:
            print(f"{temp}\t Transfer ${goal[1]-extra_savings:.2f} to brokreage for {goal[0]}")
            temp = '   '
            return_flag = False
        else:
            print(f"Enough saved for '{goal[0]}'")
            temp = '   '
    

    
    return return_flag

if __name__ == "__main__":
    main()