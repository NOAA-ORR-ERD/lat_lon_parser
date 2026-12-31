"""
Utilities for converting to/from floats to Sexagesimal:

degrees, minutes, seconds ...
"""

import math


def to_dec_deg(d=0, m=0, s=0, max=180):
    """
    dec_degrees = to_dec_deg(d=0, m=0, s=0)

    converts degrees, minutes, seconds to decimal degrees
    (returned as a float).
    """
    if not (0 <= m <= 60 and 0 <= s <= 60):
        raise ValueError("Minutes and seconds have to be between 0 and 60")

    if abs(d) > max:
        raise ValueError("Degrees have to be between -180 and 180")

    if d != int(d) and (m != 0 or s != 0):
        raise ValueError("degrees cannot have fraction unless both minutes"
                         "and seconds are zero")

    if m != int(m) and s != 0:
        raise ValueError("minutes cannot have fraction unless seconds "
                         "are zero")

    return math.copysign(abs(d) + m / 60 + s / 3600, d)


def to_deg_min(dec_degrees):
    """
    Converts from decimal (binary float) degrees to:

    Degrees, Minutes
    """
    # degrees, remainder = divmod(abs(dec_degrees), 1)

    # return math.copysign(degrees, dec_degrees), remainder * 60

    minutes = abs(dec_degrees) * 60
    degrees, minutes = divmod(minutes, 60)

    return math.copysign(degrees, dec_degrees), minutes


def to_deg_min_sec(dec_degrees):
    """
    Converts from decimal (binary float) degrees to:

    Degrees, Minutes, Seconds
    """
    # is there any reason to round?
    # seconds = round(abs(dec_degrees) * 3600, 4)
    seconds = abs(dec_degrees) * 3600
    minutes, seconds = divmod(seconds, 60)
    degrees, minutes = divmod(minutes, 60)

    return math.copysign(degrees, dec_degrees), minutes, seconds


def to_str_dec_deg(d=0, m=0, s=0):
    degrees = to_dec_deg(d, m, s)
    return to_str(degrees)


def to_str_deg_min(dec_degrees, precision=3):
    """
    Convert to deg, min form as a string, e.g.

    -45° 30.000'

    :param dec_degrees: degrees value
    :param precision=3: number of decimals of the minutes
    """
    # Round to the printed precision (0.001' by default) before splitting, so that
    # e.g. 59.9996' carries into the next degree instead of printing 60.000'
    minutes = round(abs(dec_degrees) * 60, precision)
    degrees, minutes = divmod(minutes, 60)
    return to_str(math.copysign(degrees, dec_degrees), minutes,
                  precision=precision)


def to_str_deg_min_sec(dec_degrees, precision=2):
    """
    Convert to deg, min, sec form as a string, e.g.

    -45° 30' 0.00"

    :param dec_degrees: degrees value
    :param precision=2: number of decimals of the seconds
    """
    # Round seconds to the printed precision (0.01" by default) before splitting, so that
    # e.g. 59.996" carries into the next minute instead of printing 60.00"
    seconds = round(abs(dec_degrees) * 3600, precision)
    minutes, seconds = divmod(seconds, 60)
    degrees, minutes = divmod(minutes, 60)
    return to_str(math.copysign(degrees, dec_degrees), minutes, seconds,
                  precision=precision)


def to_str(deg, min=None, sec=None, precision=None):
    """
    Convert to string form

    :param deg: degrees value
    :param min=None: minutes value
    :param sec=None: seconds value
    :param precision=None: number of decimals of the last value given. The
                           default is 6 for degrees, 3 for minutes and 2 for
                           seconds.
    """
    if min is None and sec is None:
        precision = 6 if precision is None else precision
        s = f"{deg:.{precision}f}\xb0"
    elif sec is None:
        precision = 3 if precision is None else precision
        s = f"{deg:.0f}\xb0 {min:.{precision}f}'"
    else:
        precision = 2 if precision is None else precision
        s = f"{deg:.0f}\xb0 {min:.0f}' {sec:.{precision}f}\""
    return s
