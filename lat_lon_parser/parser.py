"""
Code for parsing lat-long coordinates in "various" formats

formats supported:

Decimal degrees (easy):
   23.43
   -45.21

Decimal Degrees with quadrant:
   23.43 N
   45.21 W
   N 23.43
   W 45.21

Degrees, decimal minutes: (now it starts getting tricky!)
  23° 25.800'
  -45° 12.600'

  or

  23 25.800'
  -45 12.600'

  or

  23° 25.8' N
  45° 12.6' W

Degrees, Minutes, Seconds: (really fun!!!)

   23° 25' 48.0"
  -45° 12' 36.0"

  or

   23d 25' 48.0"
  -45d 12' 36.0"

  or

   23° 25' 48.0" N
  45° 12' 36.0" S

  or -- lots of other combinations!

  Warning: this is not testing for non-compliant strings
  -- it will let anything pass that follows one of the patterns:

  - num<any symbol>[W or E or N or S] :: decimal degrees

  - num<any symbol>num<any symbol>[W or E or N or S] :: degrees, decimal minutes

  - num <any symbol> num <any symbol> num <any symbol>[W or E or N or S] ::
    degrees, minutes, decimal seconds

  - [W or E or N or S]<any symbol>num :: decimal degrees

  - [W or E or N or S]<any symbol>num<any symbol>num :: degrees, decimal minutes

  - [W or E or N or S]<any symbol>num<any symbol>num<any symbol>num ::
    degrees, minutes, decimal seconds

  W or S will return a negative result
  W,E,N,S are not case-sensitive.

  "north, south, east, west" also work -- also not case sensitive.

  <any symbol> can be literally anything

"""
import math
import re

from . import lat_long

# the characters that can carry the sign at either end: letters, digits, minus
_SIGN_CHARS = frozenset('abcdefghijklmnopqrstuvwxyz0123456789-')


def parse(string):
    """
    Attempts to parse a latitude or longitude string

    Returns the value in floating point degrees

    If parsing fails, it raises a ValueError

    :param string: The string to parse
    "type string": str

    :returns: A float value representing degrees.
              negative for southern or western hemisphere or

    NOTE: This is a naive brute-force approach. And it's quite accepting of
          non-compliant strings. But that may be a good thing
    """

    orig_string = string

    string = string.strip().lower()
    # replace full cardinal directions:
    string = string.replace('north', 'n')
    string = string.replace('south', 's')
    string = string.replace('east', 'e')
    string = string.replace('west', 'w')
    # replace cyrillic cardinal directions:
    string = string.replace('с', 'n')
    string = string.replace('ю', 's')
    string = string.replace('в', 'e')
    string = string.replace('з', 'w')
    # treat the unicode minus sign like a hyphen-minus:
    string = string.replace('\N{MINUS SIGN}', '-')

    # in "15d 55m 20s" the s is the seconds unit, not South. Only treat it
    # as a unit when the minutes are marked with m, so "45 12 36S" stays South.
    string = re.sub(r'(\d\s*m(?:in(?:ute)?s?)?[\s,-]*\d+(?:[.,]\d+)?)'
                    r'(?:\s*sec(?:ond)?s?|s)(?![a-z])',
                    r'\1"', string)

    # the s of a plural unit word, as in "45 degrees", is not South either
    string = re.sub(r'(?<![a-z])(deg(?:ree)?|min(?:ute)?|sec(?:ond)?)'
                    r's(?![a-z])', r'\1', string)

    # punctuation at either end, as in "45 30 S," or "(-45.5)", must not hide
    # the hemisphere or the minus sign. So the sign check skips anything at
    # the ends that is not a letter, a digit or a minus. (A plain loop: a
    # regex like [^a-z0-9-]+$ takes quadratic time on long runs of spaces.)
    start, end = 0, len(string)
    while start < end and string[start] not in _SIGN_CHARS:
        start += 1
    while end > start and string[end - 1] not in _SIGN_CHARS:
        end -= 1
    trimmed = string[start:end]

    # change W and S to a negative value
    negative = -1 if trimmed.endswith(('w', 's')) else 1
    negative = -1 if trimmed.startswith(('-', 'w', 's')) else negative

    try:
        parts = re.findall(r'\d+(?:[.,]\d+)?', string)
        # to_dec_deg takes at most degrees, minutes and seconds. Anything longer
        # is not a single coordinate: a fourth number would bind to to_dec_deg's
        # max keyword and quietly raise the degree bound, and a fifth raises
        # TypeError, which this function does not promise to its callers.
        if parts and len(parts) <= 3:
            parts = [float(part.replace(',', '.')) for part in parts]
            result = math.copysign(lat_long.to_dec_deg(*parts), negative)
            if not math.isfinite(result):
                raise ValueError()
            return result
        else:
            raise ValueError()
    except ValueError:
        raise ValueError(f"{orig_string!r} is not a valid coordinate string")
