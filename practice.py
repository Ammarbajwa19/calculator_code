
import sys
import pandas as pd

# Question 1: Hello World
print("Hello, world!")

# Question 2: Print messages
print("I am learning Python programming.")
print("I want to become a Data Scientist.")

# Question 3: Comments
# Python ignores comments.
print("Python comments are useful.")

# Question 4: Variables and calculations
num_years = 4
days_per_year = 365
hours_per_day = 24
mins_per_hour = 60
secs_per_min = 60

total_secs = (
    secs_per_min
    * mins_per_hour
    * hours_per_day
    * days_per_year
    * num_years
)

print("Total seconds in four years:", total_secs)

births_per_min = 250
births_per_day = births_per_min * mins_per_hour * hours_per_day

print("Births per minute:", births_per_min)
print("Births per day:", births_per_day)

# Question 5: Titanic dataset
# Keep train.csv inside a folder named data.

titanic_data = pd.read_csv("data/train.csv")

# Calculate passenger statistics
total = len(titanic_data)
survived = (titanic_data["Survived"] == 1).sum()
minors = (titanic_data["Age"] < 18).sum()

print("Total passengers:", total)
print("Passengers survived:", survived)
print("Passengers under 18:", minors)

# Calculate fractions
survived_fraction = survived / total
minors_fraction = minors / total

print("Survival fraction:", survived_fraction)
print("Minor fraction:", minors_fraction)

# Verify answers
assert total == 891
assert survived == 342
assert minors == 113

assert round(survived_fraction, 4) == 0.3838
assert round(minors_fraction, 4) == 0.1268

print("All exercise answers verified successfully!")