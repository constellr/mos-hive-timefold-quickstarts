



from pathlib import Path
import os
import json
import datetime


def main():
    print(os.listdir())
    x=dict()
    x["operator"]= (datetime.time(hour=7, minute=0), datetime.time(hour=15, minute=0))
    x["FD"] = (datetime.time(hour=7, minute=0))
    print(len(x), type(x["FD"]))

    for i in x["operator"]:
        print(i, type(i))
    INPUTS_DIR = Path("src/employee_scheduling/Inputs")
    INPUT_EMPLOYEE_FILE = Path("Employees.json")
    with open(INPUTS_DIR/INPUT_EMPLOYEE_FILE, "r") as employee_file:
        employee_list = json.load(employee_file)
        for Employee in employee_list["Employees"]:
            print (Employee["EmployeeId"])
            print(set(Employee["EmployeeUnavailableDates"]))
            print(Employee["EmployeeUnavailableDates"][0])
            print(set(datetime.datetime.strptime(Employee["EmployeeUnavailableDates"][i],"%Y-%m-%d").date() for i in range(len(Employee["EmployeeUnavailableDates"]))))
            #for item in set(Employee["EmployeeUnavailableDates"]):
            #    print(datetime.datetime.strptime(item,"%Y-%m-%d").date())
            print(set(Employee["EmployeeSkills"]))

if __name__== "__main__":
    main()