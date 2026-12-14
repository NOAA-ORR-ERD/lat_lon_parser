"""
test_lat_lon_parser
----------------------------------

Tests for `lat_lon_parser` module.
"""

import pytest

from lat_lon_parser import parse

# note: triple quotes strings to support both ' and " in the string
# test code
test_values = [  # decimal degrees
               ('23.43', 23.43),
               ('-45.21', -45.21),
               ('23.43 N', 23.43),
               ('45.21 W', -45.21),
               ('23.43 E', 23.43),
               ('45.21 S', -45.21),
               ('23.43 n', 23.43),
               ('45.21 w', -45.21),
               ('23.43 e', 23.43),
               ('45.21 s', -45.21),

               #  degrees, minutes
               ("""23° 25.800'""", 23.43),
               ("""-45° 12.600'""", -45.21),

               ("""23° 25.800""", 23.43),
               ("""-45° 12.600""", -45.21),

               ("""23° 25.800""", 23.43),
               ("""-45° 12.600'""", -45.21),

               ("""23°25.800\N{PRIME}""", 23.43),
               ("""-45°12.600\N{PRIME}""", -45.21),

               ("""23d25.800'""", 23.43),
               ("""-45deg12.600'""", -45.21),

               ("""23Deg25.800'""", 23.43),
               ("""-45D12.600'""", -45.21),

               # degrees, minutes, just space
               ("""23 25.0""", 23.416666666667),
               ("""-45 12.0""", -45.2),

               ("""23 25""", 23.416666666667),
               ("""-45 12""", -45.2),

               ("""23 25 N""", 23.416666666667),
               ("""45 12W""", -45.2),


               # degrees, minutes, seconds
               ("""23° 25' 48.0" N""", 23.43),
               ("""45° 12' 36.0" S""", -45.21),

               ("""23 25 48.0 N""", 23.43),
               ("""45 12 36.0 S""", -45.21),

               ("""23 25 48.0""", 23.43),
               ("""-45 12 36.0""", -45.21),

               # leading hemisphere
               ("""N 23° 25' 48.0""", 23.43),
               ("""S 45° 12' 36.0""", -45.21),

               ("""N 23 25 48.0""", 23.43),
               ("""S 45 12 36.0""", -45.21),

               # leading zero
               ("""088° 53’ 23” W""", -88.889722222222),
               ("""-088° 53’ 23”""", -88.889722222222),

               # more verbose
               ("""153° 55.85′ West""", -153.930833333333),
               ("""153° 55.85′ East""", 153.930833333333),
               ("""15° 55′ 20" north""", 15.922222222222),
               ("""15d 55m 20s south""", -15.922222222222),
               # an s after the seconds is the unit, not South
               ("""15d 55m 20s""", 15.922222222222),
               ("""15d55m20s""", 15.922222222222),
               ("""15 d 55 m 20.5s""", 15.922361111111),
               ("""15deg 55min 20sec""", 15.922222222222),
               ("""15d 55mins 20 seconds""", 15.922222222222),
               ("""15d 55m 20s S""", -15.922222222222),
               ("""15d 55m 20 seconds south""", -15.922222222222),
               ("""S 15d 55m 20s""", -15.922222222222),
               ("""-15d 55m 20s""", -15.922222222222),
               # the s of a plural unit word is not South either
               ("""45 degrees""", 45.0),
               ("""45.5 degs""", 45.5),
               ("""45 degrees 30 minutes""", 45.5),
               ("""45 deg 30 mins""", 45.5),
               ("""45° 30' 15 seconds""", 45.504166666667),
               ("""45° 30' 15 secs""", 45.504166666667),
               ("""45 degrees S""", -45.0),
               ("""45 degrees 30 minutes south""", -45.5),
               ("""-45 degrees""", -45.0),

               # space on both ends:
               (""" 088° 53’ 23”   """, 88.889722222222),
               ("""   -79.123456  """, -79.123456),

               # space between the minus sign and number:
               ("""- 088° 53’ 23” """, -88.889722222222),
               ("""- 79.123456""", -79.123456),
               ("""   - 79.123456""", -79.123456),

               # no space
               ("""23°25'48.0"N""", 23.43),
               ("""45°12'36.0"S""", -45.21),

               ("""23 25 48N""", 23.43),
               ("""45 12 36S""", -45.21),

               ("""N23 25 48.0""", 23.43),
               ("""S45 12 36.0""", -45.21),

               # no zero before the decimal point
               (""".5""", 0.5),
               ("""-.25""", -0.25),
               (""".5 W""", -0.5),
               ("""45° .5'""", 45.008333333333),
               ("""45 30 .5""", 45.500138888889),
               ("""N.45 30""", 45.5),

               # minus sign as a separtor:
               (""" 45-32-12N """, 45.536666666666667),
               (""" 45d-32'-12" west """, -45.536666666666667),
               (""" 45d - 32'-12" South """, -45.536666666666667),
               (""" -45d-32'-12" """, -45.536666666666667),
               ("""- 45-32-12""", -45.536666666666667),

               # unicode minus sign (U+2212) instead of a hyphen-minus:
               ("""\N{MINUS SIGN}45.21""", -45.21),
               ("""\N{MINUS SIGN}45° 12' 36.0" """, -45.21),
               ("""\N{MINUS SIGN} 45 12 36.0""", -45.21),

               # other dashes that look like a minus sign:
               ("""\N{HYPHEN}45.21""", -45.21),
               ("""\N{NON-BREAKING HYPHEN}45.21""", -45.21),
               ("""\N{FIGURE DASH}45.21""", -45.21),
               ("""\N{EN DASH}45° 12' 36.0" """, -45.21),
               ("""(\N{EN DASH}45.21)""", -45.21),
               (""" 45\N{EN DASH}32\N{EN DASH}12N """, 45.536666666666667),

               # cyrillic number locale
               ('23,43', 23.43),
               ('-45,21', -45.21),
               ("""23° 25,800'""", 23.43),
               ("""-45° 12,600'""", -45.21),
               ("""23° 25' 48,0" """, 23.43),
               ("""45° 12' 36,0" """, 45.21),

               # cyrillic hemisphere
               ('23.43 С', 23.43),
               ('45.21 З', -45.21),
               ('23.43 В', 23.43),
               ('45.21 Ю', -45.21),
               ('23.43 с', 23.43),
               ('45.21 з', -45.21),
               ('23.43 в', 23.43),
               ('45.21 ю', -45.21),

               # commas as separators
               ("""- 45, 32, 12""", -45.536666666666667),
               ("""- 45.0, 32.0, 12.0""", -45.536666666666667),
               ("""45.5, """, 45.5),

               # punctuation at either end does not hide S, W or the minus
               ("""45 30 S,""", -45.5),
               ("""45°30'S.""", -45.5),
               ("""45.21 W;""", -45.21),
               ("""45 30 south.""", -45.5),
               ("""(45 30 S)""", -45.5),
               ("""(S 45 30)""", -45.5),
               ("""(-45.5)""", -45.5),
               (""" "45.21 W" """, -45.21),
               (""" "S 45 30" """, -45.5),
               (""" "-45.5" """, -45.5),
               ("""45 30 N,""", 45.5),
               (""" "45.5" """, 45.5),
               ("""15d 55m 20s.""", 15.922222222222),
               ("""45 degrees.""", 45.0),

               # scientific notation, as Python prints small floats
               ("""1e-05""", 1e-05),
               ("""-1e-05""", -1e-05),
               ("""2E-3""", 0.002),
               ("""1.5e-3 W""", -0.0015),
               ("""1e-7""", 1e-07),
               ("""45 30 1e-05""", 45.500000002778),
               ("""15d 55m 1e-05s""", 15.916666669444),
               # but not when the E may be East
               ("""45E-30""", 45.5),
               ("""1E05""", 1.083333333333),
               ]


@pytest.mark.parametrize("string, value", test_values)
def test_parse(string, value):
    tol = 12
    assert round(parse(string), tol) == round(value, tol)


invalid_values = ["some_crap",
                  "23.43.2",
                  # "23.43t", # this is now OK -- the t will get tossed out.
                  "23.4 14.2",  # decimal in more than one field
                  """23.2d 14' 12.22" """,  # decimal in more than one field
                  # not invalid -- could use - as a separator
                  # """3° -25' 48.0" N""",  # negative in the middle
                  # """3° 25' -48.0" N""",  # negative in the middle
                  #
                  "92 92",  # too large a minute value
                  """3° 25' 61.0" N""",  # too large a second value
                  # more numbers than degrees, minutes and seconds. A fourth
                  # used to reach to_dec_deg's max keyword and raise the degree
                  # bound, and a fifth raised TypeError rather than ValueError.
                  "1 2 3 4 5",
                  """23° 25' 48.0" N, 45° 12' 36.0" W""",  # a pair, not one coordinate
                  """45° 12' 36.05" N 100m""",  # trailing altitude
                  "190 0 0 200",  # out of range degrees, with max overridden
                  "2024-01-15 23 25 48",  # date prefix
                  "1e+16",  # too large
                  ]


@pytest.mark.parametrize("string", invalid_values)
def test_parse_invalid(string):
    with pytest.raises(ValueError):
        parse(string)
#    assert False
