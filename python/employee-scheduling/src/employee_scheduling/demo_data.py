from datetime import date, datetime, time, timedelta
from itertools import product
from enum import Enum
from random import Random
from typing import Generator
from dataclasses import dataclass, field

from .domain import *
from pathlib import Path

import json

class DemoData(Enum):
    SMALL = 'SMALL'
    LARGE = 'LARGE'


@dataclass(frozen=True, kw_only=True)
class CountDistribution:
    count: int
    weight: float


def counts(distributions: tuple[CountDistribution, ...]) -> tuple[int, ...]:
    return tuple(distribution.count for distribution in distributions)


def weights(distributions: tuple[CountDistribution, ...]) -> tuple[float, ...]:
    return tuple(distribution.weight for distribution in distributions)


DEFAULT_DAYS_IN_SCHEDULE=31

@dataclass(kw_only=True)
class ConShiftParameters:
    locations: tuple[str, ...]
    required_skills: tuple[str, ...]
    days_in_schedule: int
    employee_count: int
    shift_count_distribution: tuple[CountDistribution, ...]
    availability_count_distribution: tuple[CountDistribution, ...]
    random_seed: int = field(default=37)

def generate_con_shift_parameters()->ConShiftParameters:

    ShiftParameters= ConShiftParameters(
        locations=("Operator", "Flight_Director"),
        required_skills=("Operator", "Flight_Director"),
        days_in_schedule=5,
        employee_count=5,
        shift_count_distribution=(
            CountDistribution(count=1, weight=0.9),
            CountDistribution(count=2, weight=0.1)
        ),
        availability_count_distribution=(
            CountDistribution(count=1, weight=4),
            CountDistribution(count=2, weight=3),
            CountDistribution(count=3, weight=2),
            CountDistribution(count=4, weight=1)
        ),
        random_seed=37
    )
    return ShiftParameters



SHIFT_LENGTH = timedelta(hours=8)
SHIFT_LENGTH_FD= timedelta(hours=8)
MORNING_SHIFT_START_TIME = time(hour=7, minute=30)
AFTERNOON_SHIFT_START_TIME = time(hour=15, minute=0)
NIGHT_SHIFT_START_TIME = time(hour=23, minute=0)

SHIFT_START_TIMES_COMBOS = (
    (MORNING_SHIFT_START_TIME,),
    (MORNING_SHIFT_START_TIME,),
)


location_to_shift_start_time_list_map = dict()


def earliest_monday_on_or_after(target_date: date):
    """
    Returns the date of the next given weekday after
    the given date. For example, the date of next Monday.

    NB: if it IS the day we're looking for, this returns 0.
    consider then doing onDay(foo, day + 1).
    """
    days = (7 - target_date.weekday()) % 7
    return target_date + timedelta(days=days)



def generate_demo_data ()->EmployeeSchedule:

    global location_to_shift_start_time_list_map
    #create employee instances from a JSON file
    employees = []
    INPUTS_DIR = Path("src/employee_scheduling/Inputs")
    INPUT_EMPLOYEE_FILE = Path("Employees.json")
    with open(INPUTS_DIR/INPUT_EMPLOYEE_FILE, "r") as employee_file:
        employee_list = json.load(employee_file)
        for employee in employee_list["Employees"]:
            employees.append(
            Employee(name=employee["EmployeeId"],
                     skills=set(employee["EmployeeSkills"]), 
                     unavailable_dates=set(datetime.strptime(employee["EmployeeUnavailableDates"][i], "%Y-%m-%d").date() for i in range(len(employee["EmployeeUnavailableDates"]))),
                     undesired_dates=set(datetime.strptime(employee["EmployeeUndesiredDates"][i], "%Y-%m-%d").date() for i in range(len(employee["EmployeeUndesiredDates"]))),
                     desired_dates=set(datetime.strptime(employee["EmployeeDesiredDates"][i], "%Y-%m-%d").date() for i in range(len(employee["EmployeeDesiredDates"])))
                )
            )

    #create shifts
    shifts: list[Shift] = []
    #start_date = earliest_monday_on_or_after(date.today())
    start_date= datetime(2025,3,17)

    shiftParameters=generate_con_shift_parameters()
    shift_template_index = 0

    #fix this
    for location in shiftParameters.locations:
        location_to_shift_start_time_list_map[location] = SHIFT_START_TIMES_COMBOS[shift_template_index]
        shift_template_index = (shift_template_index + 1) % len(SHIFT_START_TIMES_COMBOS)

    #fix this!
    def id_generator():
        current_id = 0
        while True:
            yield str(current_id)
            current_id += 1

    ids = id_generator()

    for i in range(DEFAULT_DAYS_IN_SCHEDULE):
        current_date = start_date + timedelta(days=i)
        if current_date.weekday()==5 or current_date.weekday()==6:
            continue
        else:
            shifts += generate_shifts_for_day(shiftParameters, current_date,ids)

    shift_count = 0
    for shift in shifts:
        shift.id = str(shift_count)
        shift_count += 1

    #Create the EmployeeSchedule instance
    return EmployeeSchedule(
        employees=employees,
        shifts=shifts
    )



def generate_shifts_for_day(parameters: ConShiftParameters, current_date: date,
                            ids: Generator[str, any, any]) -> list[Shift]:
    global location_to_shift_start_time_list_map
    shifts = []
    for location in parameters.locations:
        shift_start_times = location_to_shift_start_time_list_map[location]
        for start_time in shift_start_times:
            print(location,start_time)
            shift_start_date_time = datetime.combine(current_date, start_time)
            if location=="Operator":
                shift_end_date_time = shift_start_date_time + SHIFT_LENGTH
            else:
                shift_end_date_time = shift_start_date_time + SHIFT_LENGTH_FD
            
            if location=="Flight_Director":
                required_skill = "Flight_Director"
            else:
                required_skill = "Operator"
            shifts.append(Shift(
                id=next(ids),
                start=shift_start_date_time,
                end=shift_end_date_time,
                location=location,
                required_skill=required_skill))
    return shifts
