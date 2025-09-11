# -*- coding: utf-8 -*-
"""
Created on Wed Sep 10 23:52:40 2025

@author: ericdvet
"""

import pandas as pd

def main():
    
    current_age = 23
    salary = 120000
    current_retirement_savings =  0
    
    retirement_planning(salary = salary, current_age = current_age,
                        current_retirement_savings = current_retirement_savings)
    

    
# ========
# Expected social security benefits (Table 4-1) for an individual income
# earner.
expected_social_security_benefits = {
    10000: 525,
    20000: 755,
    30000: 940,
    40000: 1130,
    50000: 1310,
    60000: 1500,
    70000: 1670,
    80000: 1760,
    90000: 1845,
    100000: 1925,
    120000: 2035,
    150000: 2070
    }
expected_social_security_benefits = pd.DataFrame(
    list(expected_social_security_benefits.items()),
    columns=["Annual earnings", "Approximate monthly benefit (Value in Today's Dollars)"]
)
expected_social_security_benefits = expected_social_security_benefits.set_index("Annual earnings")
# ========

# ========
# Growth Multiplier
growth_multiplier = [
    [26, 4.8, 0.001],
    [28, 4.4, 0.001],
    [30, 4.1, 0.001],
    [32, 3.8, 0.001],
    [34, 3.5, 0.001],
    [36, 3.2, 0.001],
    [38, 3.0, 0.002],
    [40, 2.8, 0.002],
    [42, 2.6, 0.002],
    [44, 2.4, 0.002],
    [46, 2.2, 0.003],
    [48, 2.0, 0.003],
    [50, 1.9, 0.004],
    [52, 1.7, 0.005],
    [54, 1.6, 0.006],
    [56, 1.5, 0.007],
    [58, 1.4, 0.009],
    [60, 1.3, 0.013],
    [62, 1.2, 0.020],
    [64, 1.1, 0.041],
]
growth_multiplier = pd.DataFrame(
    list(growth_multiplier),
    columns=["Your current age", "Growth multiplier", "Savings factor"]
)
growth_multiplier = growth_multiplier.set_index("Your current age")
# ========

def retirement_planning(salary : float, current_age : int, 
                        current_retirement_savings : float,
                        visualize : bool = True):
    """
    Retirement planning based on Table 4-2 of Tyson. Assumes that you are going
    to retire at age 66 and that your investments will produce an average 
    return that is 4 percent higher than the rate of inflation.

    Parameters
    ----------
    salary : float
        Salari in $.
    current_age : int
        Current age in years.
    current_retirement_savings : float
        Amount saved in retirement accounts.
    visualize : bool, optional
        Visualization flag. The default is True.

    Returns
    -------
    dict
        Dictionary containing:
            "annual_retirement_income"
            "annual_social_security"
            "annual_pension_benefits"
            "annual_retirement_income_from_savings"
            "savings_needed"
            "current_retirement_savings"
            "current_savings_at_retirement"
            "amount_needed"
            "amount_needed_monthly"

    """
    
    # Annual retirement income needed in today's dollars (/year)
    annual_retirement_income = salary * 0.65
    
    # https://stackoverflow.com/questions/12141150/from-list-of-integers-get-number-closest-to-a-given-value
    closest_index = min(expected_social_security_benefits.index.values, key=lambda x:abs(x-salary))

    # Annual social security (/year)
    annual_social_security = 12 * expected_social_security_benefits.at[closest_index, "Approximate monthly benefit (Value in Today's Dollars)"]

    # Annual pension benefits (/year). Should be multiplied by 60% if it doesn't 
    # increase with inflation during retirement.
    # TODO: Need to ask my benefits department
    annual_pension_benefits = 0
    
    # Annual retirement income needed from personal savings (/year)
    annual_retirement_income_needed = annual_retirement_income - annual_social_security - annual_pension_benefits
    
    # Savings needed to retire at age 66
    savings_needed = annual_retirement_income_needed * 15
    
    # Value of current retirement savings
    current_retirement_savings = current_retirement_savings
    
    closest_index = min(growth_multiplier.index.values, key=lambda x:abs(x-current_age))
    
    # Value of current retirement savings at retirement.
    current_retirement_savings_retirement = current_retirement_savings * growth_multiplier.at[closest_index, "Growth multiplier"]
    
    # Amount you need to save
    amount_needed = savings_needed - current_retirement_savings_retirement
    
    # Amount needed to save per month
    amount_needed_monthly = amount_needed * growth_multiplier.at[closest_index, "Savings factor"]
    
    if visualize:
        print(f"{'Retirement Income or Needs':<55} {'Amount':>12}")
        print("-")
        print(f"{'Annual retirement income needed in today`s dollars:':<55} {annual_retirement_income:>12.2f}/year")
        print(f"{'Annual social security:':<55} {annual_social_security:>12.2f}/year")
        print(f"{'Annual pension benefits:':<55} {annual_pension_benefits:>12.2f}/year")
        print(f"{'Annual retirement income needed from personal savings:':<55} {annual_retirement_income_needed:>12.2f}/year")
        print(f"{'Savings needed to retire at age 66:':<55} {savings_needed:>12.2f}")
        print(f"{'Value of current retirement savings:':<55} {current_retirement_savings:>12.2f}")
        print(f"{'Value of current retirement savings at retirement:':<55} {current_retirement_savings_retirement:>12.2f}")
        print(f"{'Amount you still need to save:':<55} {amount_needed:>12.2f}")
        print(f"{'Amount you need to save per month:':<55} {amount_needed_monthly:>12.2f}")
        
    return {
        "annual_retirement_income": annual_retirement_income,
        "annual_social_security": annual_social_security,
        "annual_pension_benefits": annual_pension_benefits,
        "annual_retirement_income_needed": annual_retirement_income_needed,
        "savings_needed": savings_needed,
        "current_retirement_savings": current_retirement_savings,
        "current_savings_at_retirement": current_retirement_savings_retirement,
        "amount_needed": amount_needed,
        "amount_needed_monthly": amount_needed_monthly,
    }
    
if __name__ == "__main__":
    main()