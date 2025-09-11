# -*- coding: utf-8 -*-
"""
Created on Thu Sep 11 08:01:28 2025

@author: ericdvet
"""

import yfinance as yf
from curl_cffi import requests
import pandas as pd
import matplotlib.pyplot as plt

# Imitating chrome to absolve rate limits on Python scripts
session = requests.Session(impersonate="chrome")
ticker = yf.Ticker('...', session=session)

def main():
    
    current_age = 23
    retirement_age = 66
    salary = 120000
    conservative_flag = True
    
    retirement_amount_needed = 15 * salary * 0.65
    
    holdings = [
        ['VTSAX' , 7046.54],
        ['VTIAX', 0],
        ['VGT', 3137.55],
        ['VMFXX', 6.12]
        ]
    
    IP = InvestmentPortfolio(holdings, conservative_flag=conservative_flag)
    holdings = IP.get_holdings()
    IP.retirement_portfolio(current_age, retirement_amount_needed)
    
        
    # print(total_over_years)
        

    
class InvestmentPortfolio:
    
    def __init__(self, holdings : list, conservative_flag=True):
        
        self.holdings = holdings
        for i, holding in enumerate(holdings):
            fund = yf.Ticker(holding[0])
            hist = fund.history(period="max") 
            
            # Case of money market fund (price stays ~1.00)
            if holding[0] == "VMFXX" or (hist['Close'].max() - hist['Close'].min() == 0):
                # Using a rough average for bond yield
                cagr = 0.03
            else:
                # Normal compound annual growth rate from 10 years of history
                start_price = hist['Close'].iloc[0]
                end_price = hist['Close'].iloc[-1]
                years = (hist.index[-1] - hist.index[0]).days / 365
                cagr = (end_price / start_price) ** (1/years) - 1
                
                if cagr > 0.1:  # Hard capping CAGR at 10% to remain conservative
                    cagr = 0.1
                    
            if conservative_flag:
                cagr = max(cagr - 0.03, 0.0)
                
            self.holdings[i].append(float(cagr))
            
    def get_holdings(self):
        return self.holdings
    
    def retirement_portfolio(self, current_age : int, 
                             retirement_amount_needed : float,
                             retirement_age : int = 66,
                             visualize = True):
        years = list(range(current_age, retirement_age))
        
        
        # Initialize with current balances
        balances = [holding[1] for holding in self.holdings]
        cagrs = [holding[2] for holding in self.holdings]
        
        total_over_years = []
        for year in years:
            total = 0
            for i in range(len(self.holdings)):
                # Grow each balance forward one year
                balances[i] = balances[i] * (1 + cagrs[i])
                
                
                total += balances[i]
            total_over_years.append(total)
            
        initial_portfolio_total = total_over_years[-1]
        # balances_at_retirement = balances
        
        while years[-1] < 100:
            # Grow balances by CAGR
            for i in range(len(balances)):
                balances[i] = balances[i] * (1 + cagrs[i])
            
            # Compute total after growth
            total = sum(balances)
            
            # Withdraw 4% of initial retirement portfolio (classic 4% rule)
            withdrawal = total_over_years[-1] * 0.04
            total_after_withdrawal = total - withdrawal
            
            # Reduce balances proportionally
            for i in range(len(balances)):
                balances[i] -= balances[i] / total * withdrawal
            
            # Record and increment year
            total_over_years.append(total_after_withdrawal)
            years.append(years[-1] + 1)
            
        if visualize:
            self.visualize_portfolio(years, total_over_years, retirement_amount_needed)
            
        return total_over_years, years
    
    def visualize_portfolio(self, years : list, total_over_years : list,
                            amount_needed : float):
        plt.figure()
        
        # Main line plot
        plt.plot(years, total_over_years, label="Portfolio Value", color='blue', linewidth=2)
        
        # Add markers at every 10-year interval
        for i, year in enumerate(years):
            if (year) % 10 == 0:  # every 10 years
                plt.scatter(year, total_over_years[i], color='red', s=50, zorder=5)
                plt.text(year - 5, total_over_years[i]*1.02, f"${total_over_years[i]/1000:,.0f}k", 
                         ha='center', va='bottom', fontsize=10, fontweight='bold')
        
        # Labels and title
        plt.xlabel("Age")
        plt.ylabel("Portfolio Value ($)")
        plt.grid(True, linestyle='--', alpha=0.7)
        # plt.ylim(0, max(total_over_years)*1.15)
        plt.yticks(fontsize=10)
        plt.tight_layout()
        plt.axhline(y=amount_needed, color='r', linestyle='--', label='Amount needed')
        plt.legend()
        plt.yscale("log")
        plt.show()
                
        # fund_labels = []
        # for label in self.holdings:
        #     fund_labels.append(label[0])
        
        # # Pie chart
        # plt.figure(figsize=(8, 8))
        # plt.pie(
        #     balances_at_retirement,
        #     labels=fund_labels,
        #     autopct='%1.1f%%',
        #     startangle=140,
        #     colors=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        # )
        # plt.title("Portfolio Allocation at Retirement")
        # plt.show()

if __name__ == "__main__":
    main()