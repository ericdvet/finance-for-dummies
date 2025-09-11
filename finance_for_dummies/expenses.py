# -*- coding: utf-8 -*-
"""
Created on Wed Sep 10 15:43:03 2025

Classes and functions pertaining to creating an expense report.

@author: ericdvet
"""

import pandas as pd
from datetime import datetime
# import datetime
import numpy as np
import os
import matplotlib.pyplot as plt
from difflib import get_close_matches

def main():
    
    new_data_file_path = "credit2.csv"
    expenses_log_file_path = "spending_log.csv"
    
    ER = ExpensesReporter(expenses_log_file_path)
    ER.new_data(new_data_file_path)
    ER.create_spending_report(salary=120000, bonus=5000, visualize=True)
    
    # ===
    

    

empty_column = [0.0, 0.0, 0.0] # Total spending, monthly average, percentage of total income
# This is the list that should be updated
CATEGORY_LIST = {
    "Taxes, taxes, taxes (income)": [
        "Taxes, taxes, taxes (income)"
    ],
    "Housing": [
        "Rent", "Utilities", "Furniture/appliances"
    ],
    "Food": [
        "Groceries", "Restaurants and take-out"
    ],
    "Transportation": [
        "Gasoline", "Maintenance/repairs", "Tolls and parking"
    ],
    "Lifestyle": [
        "Style", "Entertainment", "Holidays", "Gifts", "Hobbies",
        "Subscriptions", "Personal care"
    ],
    "Professional Services": [
        "Accountant/attorney/financial advisor"
    ],
    "Health Care": [
        "Physicians and hospitals", "Drugs", "Dental and vision", "Therapy"
    ],
    "Insurance": [
        "Homeowner's/renter's", "Auto", "Health", "Life", "Disability", "Umbrella liability"
    ],
    "Charity": [
        "Charitable donations"
    ],
    "Family & Misc": [
        "Family", "Reimburse", "Other"
    ]
}



class ExpensesReporter:
    def __init__(self, expenses_log_file_path : str):
        
        self.expenses_log_file_path = expenses_log_file_path
        
        if os.path.exists(expenses_log_file_path):
            self.expenses_log = pd.read_csv(expenses_log_file_path)
        else:
            d = {"Date": [], "Amount": [], "Description": [], "Category": []}
            self.expenses_log = pd.DataFrame(d)
            self.expenses_log.to_csv(self.expenses_log_file_path, index=False)
            print(f"Initialized {self.expenses_log_file_path}")
        
        # Just in case the dates are strings
        date_format = "%Y-%m-%d"
        for i, row in self.expenses_log.iterrows():
            date = row["Date"][:10]
            self.expenses_log.at[i, "Date"] = datetime.strptime(date, date_format)
            
    def load_new_data(self, new_data_file_path : str):
        
        names = ["Date", "Amount", "Null 1", "Null 2", "Description"]
        
        df = pd.read_csv(new_data_file_path, header=None, names = names)
        
        
        date_format = "%m/%d/%Y"
        for i, row in df.iterrows():
            df.at[i, 'Date'] = datetime.strptime(row["Date"], date_format)
            
        expenses_log_columns = ["Date", "Amount", "Description", "Category"]
            
        expenses_log = {"Date": df["Date"].values,
                    "Amount": df["Amount"].values,
                    "Description": df["Description"].values,
                    "Category": ""}

        
        expenses_df = pd.DataFrame(data=expenses_log, 
                                   columns=expenses_log_columns)
        
        return expenses_df
    
    def categorize_new_data(self, expenses_df : pd.DataFrame):
    
        _, category_names = self._flatten_categories()
        
        for i, row in expenses_df.iterrows():
            print(f">> {row['Description']}")
            category = ["test1", "test2"]
            while True:
                category = input("Enter category: ")
                category = get_close_matches(category, category_names)
                if len(category) == 1:
                    category = category[0]
                    break
                else:
                    print("Please use a category from the keys on the right:.")
                    for key, value in CATEGORY_LIST.items():
                        print(f"{key:30}: {value}")
            print(f"Placing in category: {category}")
            print()
            expenses_df.at[i, 'Category'] = category
            
        print(expenses_df)
            
        return expenses_df
    
    def update_new_data(self, expenses_df : pd.DataFrame):
        
        for j, row in enumerate(self.expenses_log["Description"]):
            expenses_df = expenses_df[expenses_df["Description"] != row]
        
        print(f"Updated {self.expenses_log_file_path} with {expenses_df.size} entries.")
                    
        self.expenses_log = pd.concat([self.expenses_log, expenses_df])
        self.expenses_log.to_csv(self.expenses_log_file_path, index=False)
    
    def new_data(self, new_data_file_path : str):
        
        expenses_df = self.load_new_data(new_data_file_path)
        expenses_df = self.categorize_new_data(expenses_df)
        self.update_new_data(expenses_df)
    
    def _flatten_categories(self):
        category_list = {}
        for group_name, subcategories in CATEGORY_LIST.items():
            for subcategory in subcategories:
                category_list[subcategory] = empty_column.copy()
        
        category_names = list(category_list.keys())
        
        return category_list, category_names
        
    def create_spending_report(self, salary : float, bonus : float = 0,
                               start_date : datetime = None, 
                               end_date : datetime = None, visualize:bool = True):
        
        category_list, _ = self._flatten_categories()
        
        categories = pd.DataFrame(category_list, index = [
            "Total spending", "Monthly average", "Percentage of total income"])
        
        for index, row in self.expenses_log.iterrows():
            
            # Skipping items outside the date range
            if start_date != None:
                if row["Date"] < start_date:
                    continue
            if end_date != None:
                if row["Date"] > end_date:
                    continue
                
            # Updating the total spending tab
            if row["Category"] in categories.columns:
                old_value = categories.loc["Total spending", row["Category"]]
                if isinstance(row["Amount"], str):
                    updated_value =  row["Amount"].replace("$", '')
                    updated_value =  float(updated_value.replace(',', ''))
                else:
                    updated_value = row["Amount"]
                categories.loc["Total spending", row["Category"]] = old_value - updated_value
            else:
                raise ValueError(f"Category [{row['Category']}] for {row['Description']} not available")
        
        if start_date is None:
            start_date = self.expenses_log["Date"].min()
        else:
            if start_date < self.expenses_log["Date"].min():
                start_date = self.expenses_log["Date"].min()
        if end_date == None:
            end_date = datetime.today()
        total_months = end_date - start_date
        total_months = total_months.days / 30.436875 # average month length
        salary_adjusted = salary * total_months / 12.0 + bonus
        
        total = 0
        
        for index, column in enumerate(categories):
            spending = categories.loc["Total spending", column]
            total += spending
            categories.loc["Monthly average", column] = spending / total_months
            categories.loc["Percentage of total income", column] = spending / salary_adjusted * 100
            
        total_params = {"Total spending" : total, 
                        "Monthly average": total / total_months, 
                        "Percentage of total income": total / salary_adjusted}
        
        if visualize:
            self.visualize_spending(categories, total_params)
            
        return categories
    
    def visualize_spending(self, categories : pd.DataFrame, total_params : dict):
        
        # Print the table in the form from the book
        print()
        print(f"{'Category':28}{'Total':10}{'Monthly':10}{'Percentile':10}")
        print("-")
        for group_name, subcategories in CATEGORY_LIST.items():
            print(f"{group_name:28}", end='')
            if len(subcategories) > 1:
                print()
            for subcategory in subcategories:
                if len(subcategories) > 1:
                    print(f"   {subcategory:25}", end="")
                print(f"{categories.loc['Total spending', subcategory]:10.2f}", end="")
                print(f"{categories.loc['Monthly average', subcategory]:10.2f}", end="")
                print(f"{categories.loc['Percentage of total income', subcategory]:10.2f}")
        print("-")
        print(f"{'Total':28}{total_params['Total spending']:10.2f}{total_params['Monthly average']:10.2f}{total_params['Percentage of total income']:10.2f}")
                
            # print("-")
        
        categories = categories.sort_values(axis=1, by="Total spending", ascending=False)
        # Visual plot
        plt.figure()
        plt.bar(categories.columns, categories.loc["Total spending"].values)
        plt.xticks(rotation='vertical')
        # plt.yscale('log')
        
if __name__ == "__main__":
    main()