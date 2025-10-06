import pandas as pd


a = pd.read_excel('./shedules/schedule_06-10-2025_5-11.xls')
a = a.to_json()
