"""Ages."""

import os

ADULT_AGE = 18
RETIREMENT_AGE = 65


def is_adult(age):
    return age >= ADULT_AGE


def is_old(age):
    return RETIREMENT_AGE < age
