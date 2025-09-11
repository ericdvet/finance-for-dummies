# -*- coding: utf-8 -*-
"""
Created on Wed Sep 10 15:43:03 2025

Classes and functions pertaining to creating an expense report.

@author: ericdvet
"""

import pandas as pd
from datetime import datetime
# import datetime
import os
import matplotlib.pyplot as plt
from difflib import get_close_matches

def main():
    print("Use of this library can be found in ../scripts/expenses.py")
    
    # ===
    

# This is the list that should be updated
CATEGORY_LIST = {
    "Taxes, taxes, taxes (income)": [
        "Taxes, taxes, taxes (income)"
    ],
    "Housing": [
        "Rent", "Utilities", "Furniture/appliances"
    ],
    "Food": [
        "Groceries", "Restaurants"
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
LUXURIES = ["Holidays", "Gifts", "Family", "Other"]

class ExpensesReporter:
    def __init__(self, expenses_log_file_path : str):
        """
        Initialize ExpensesReporter class.

        Parameters
        ----------
        expenses_log_file_path : str
            Path to expenses log csv.

        Returns
        -------
        None.

        """
        
        self.expenses_log_file_path = expenses_log_file_path
        
        # Load or create expenses log csv.
        if os.path.exists(expenses_log_file_path):
            self.expenses_log = pd.read_csv(expenses_log_file_path)
        else:
            d = {"Date": [], "Amount": [], "Description": [], "Category": []}
            self.expenses_log = pd.DataFrame(d)
            self.expenses_log.to_csv(self.expenses_log_file_path, index=False)
            print(f"Initialized {self.expenses_log_file_path}")
        
        # Ensure dates are converted to datetime before being used.
        date_format = "%Y-%m-%d"
        for i, row in self.expenses_log.iterrows():
            date = row["Date"][:10]
            self.expenses_log.at[i, "Date"] = datetime.strptime(date, date_format)
            
    def load_new_data(self, new_data_file_path : str):
        """
        Load new data from csv. Expects the Wells Fargo statement format
        ["Date", "Amount", "Null 1", "Null 2", "Description"]

        Parameters
        ----------
        new_data_file_path : str
            Path to new data.

        Returns
        -------
        expenses_df : TYPE
            New data converted to expenses log format.

        """
        
        # Wells Fargo statement format
        names = ["Date", "Amount", "Null 1", "Null 2", "Description"]
        
        # Load CSV, adding names as the header
        df = pd.read_csv(new_data_file_path, header=None, names=names)
        
        # Converting dates to datetime
        date_format = "%m/%d/%Y"
        for i, row in df.iterrows():
            df.at[i, 'Date'] = datetime.strptime(row["Date"], date_format)
        
        # Assembling DataFrame in expenses log format
        expenses_log_columns = ["Date", "Amount", "Description", "Category"]
        expenses_log = {"Date": df["Date"].values,
                    "Amount": df["Amount"].values,
                    "Description": df["Description"].values,
                    "Category": ""}
        expenses_df = pd.DataFrame(data=expenses_log, 
                                   columns=expenses_log_columns)
        
        return expenses_df
    
    def categorize_new_data(self, expenses_df : pd.DataFrame):
        """
        Categorize new data using user input.

        Parameters
        ----------
        expenses_df : pd.DataFrame
            New data in expenses log formatting.

        Returns
        -------
        expenses_df : TYPE
            New data in expenses log formatting with the categories filled out.

        """
        
        # Category names to print later
        _, category_names = self._flatten_categories()
        category_names.append("Ignore")
        
        for i, row in expenses_df.iterrows():
            print(f">> {row['Amount']}    {row['Date']}    {row['Description']} ")
            category = ["test1", "test2"]
            while True:
                category = input("Enter category: ")
                category = get_close_matches(category, category_names)
                if len(category) == 1:  # If there's only one viable category match, use it
                    category = category[0]
                    break
                
                else:                   # Repeat prompt until viable category match found
                    print("Please use a category from the keys on the right:.")
                    for key, value in CATEGORY_LIST.items():
                        print(f"{key:30}: {value}")
                    print("Use 'Ignore' to ignore the charge.")
                    print(f">> {row['Description']}")
            print(f"Placing in category: {category}")
            print()
            if category != 'Ignore':
                expenses_df.at[i, 'Category'] = category
            
        return expenses_df
    
    def update_new_data(self, expenses_df : pd.DataFrame):
        """
        Update the spending log with the new data.

        Parameters
        ----------
        expenses_df : pd.DataFrame
            New data in expenses log format with categories filled out.

        Returns
        -------
        None.

        """
        
        # Ensure no repeats
        for j, row in enumerate(self.expenses_log["Description"]):
            expenses_df = expenses_df[expenses_df["Description"] != row]
        
        print(f"Updated {self.expenses_log_file_path} with {expenses_df.size} entries.")
                    
        # Update and save expenses log without the index
        self.expenses_log = pd.concat([self.expenses_log, expenses_df])
        self.expenses_log.to_csv(self.expenses_log_file_path, index=False)
    
    def new_data(self, new_data_file_path : str):
        """
        Calls the entire new data pipeline:
            load_new_data -> categorize_new_data -> update_new_data

        Parameters
        ----------
        new_data_file_path : str
            Path to new data.

        Returns
        -------
        None.

        """
        
        expenses_df = self.load_new_data(new_data_file_path)
        expenses_df = self.categorize_new_data(expenses_df)
        self.update_new_data(expenses_df)
    
    def _flatten_categories(self):
        """
        Private function to flatten categories

        Returns
        -------
        category_list : TYPE
            Flattened list of all categories as a dictionary.
        category_names : TYPE
            List of category names.

        """
        
        # Total spending, monthly average, percentage of total income
        empty_column = [0.0, 0.0, 0.0] 
        
        category_list = {}
        for group_name, subcategories in CATEGORY_LIST.items():
            for subcategory in subcategories:
                category_list[subcategory] = empty_column.copy()
        
        category_names = list(category_list.keys())
        
        return category_list, category_names
        
    def create_spending_report(self, salary : float, bonus : float = 0,
                               start_date : datetime = None, 
                               end_date : datetime = None, visualize:bool = True):
        """
        Generates the spending report.

        Parameters
        ----------
        salary : float
            Salary.
        bonus : float, optional
            Bonus. The default is 0.
        start_date : datetime, optional
            Start date from which to use expenses. The default is None.
        end_date : datetime, optional
            End date to which to use expenses. The default is None.
        visualize : bool, optional
            Visualization flag. The default is True.

        Returns
        -------
        categories : TYPE
            Returns the spending report.

        """
        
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
                print(f"WARNING: Category [{row['Category']}] for {row['Description']} not available")
        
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
        total_no_luxury = 0
        
        for index, column in enumerate(categories):
            spending = categories.loc["Total spending", column]
            total += spending
            if column not in LUXURIES:
                total_no_luxury += spending
            categories.loc["Monthly average", column] = spending / total_months
            categories.loc["Percentage of total income", column] = spending / salary_adjusted * 100
            
            
        total_params = {"Total spending" : total, 
                        "Monthly average": total / total_months, 
                        "Percentage of total income": total / salary_adjusted}
        total_no_luxury_params = {"Total spending" : total_no_luxury, 
                        "Monthly average": total_no_luxury / total_months, 
                        "Percentage of total income": total_no_luxury / salary_adjusted}
        
        if visualize:
            self.visualize_spending(categories, total_params,
                                    total_no_luxury_params)
            
        return categories, total_params, total_no_luxury_params
    
    def visualize_spending(self, categories : pd.DataFrame, total_params : dict,
                           total_no_luxury_params : dict):
        """
        Prints the spending report in the format that Personal Finanice for 
        Dummies has in Table x.

        Parameters
        ----------
        categories : pd.DataFrame
            DESCRIPTION.
        total_params : dict
            DESCRIPTION.

        Returns
        -------
        None.

        """
        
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
        print(f"{'Total w/ luxuries':28}{total_no_luxury_params['Total spending']:10.2f}{total_no_luxury_params['Monthly average']:10.2f}{total_no_luxury_params['Percentage of total income']:10.2f}")
        
        # Simple bar plot sorted from highest to lowest expenses
        categories = categories.sort_values(axis=1, by="Total spending", ascending=False)

        plt.figure()
        plt.bar(categories.columns, categories.loc["Total spending"].values)
        plt.xticks(rotation='vertical')
        
    def sort_and_save(self):
        """
        Sort by date and save expenses log.

        Returns
        -------
        None.

        """
        self.expenses_log = self.expenses_log.sort_values(by="Date")
        self.expenses_log.to_csv(self.expenses_log_file_path, index=False)
        
    def purge(self):
        """
        Purge rows of empty log after prompting for confirmation.

        Returns
        -------
        None.

        """
        
        for i, row in self.expenses_log.iterrows():
            if pd.isna(row["Category"]):
                print(f">> {row['Amount']}    {row['Date']}    {row['Description']} ")
                category = input("Enter y to delete: ")
                if category == 'y':
                    self.expenses_log = self.expenses_log.drop(i)
                    
        self.expenses_log.to_csv(self.expenses_log_file_path, index=False)

        
if __name__ == "__main__":
    main()