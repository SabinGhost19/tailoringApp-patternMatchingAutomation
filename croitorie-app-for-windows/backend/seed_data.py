"""Static seed metadata: the verified person -> .gemx file mapping and the
mapping from Gemini CSV measurement names to DB fields.

The filename mapping is explicit (not derived) because two people use an
irregular '-N-' infix (AZOMAN, BABAU). Verified against the 20 .gemx files.
"""

# nume -> (jacket_file [VUB-*], pants_file [PUB-*])
PERSON_FILE_MAP = {
    "AZOMAN ANDREI":      ("VUB-N-AZOMAN.gemx",  "PUB-N-AZOMAN.gemx"),
    "BABAU GABRIEL":      ("VUB-N-BABAU.gemx",   "PUB-N-BABAU.gemx"),
    "BIVOLARU ALEXANDRU": ("VUB-BIVOLARUA.gemx", "PUB-BIVOLARUA.gemx"),
    "BIVOLARU DANIEL":    ("VUB-BIVOLARUD.gemx", "PUB-BIVOLARUD.gemx"),
    "BOC VLAD":           ("VUB-BOC.gemx",       "PUB-BOC.gemx"),
    "BONCU PETRU":        ("VUB-BONCU.gemx",     "PUB-BONCU.gemx"),
    "BUCURA SILVIU":      ("VUB-BUCURA.gemx",    "PUB-BUCURA.gemx"),
    "BUSOIU OVIDIU":      ("VUB-BUSOIU.gemx",    "PUB-BUSOIU.gemx"),
    "BUTURUGA ALEXANDRU": ("VUB-BUTURUGA.gemx",  "PUB-BUTURUGA.gemx"),
    "CHIRITA ADRIAN":     ("VUB-CHIRITA.gemx",   "PUB-CHIRITA.gemx"),
}

# Normalised Gemini measurement name -> DB field. Keys are matched after
# normalisation (uppercase, diacritics/spaces/dots removed) in seed.py.
VESTON_CSV_MAP = {
    "12BUST": "v_bust",      # "1/2 BUST"
    "LATSP": "v_lat_sp",     # "LAT. SP"
    "12TALIE": "v_talie",    # "1/2 TALIE"
    "12SOLD": "v_sold",      # "1/2 SOLD"
    "LGMISP": "v_lg_mi_sp",  # "LG.MI SP"
    "BICEPS": "v_biceps",
    "LGMANECA": "v_lg_maneca",  # "LG MANECA"
}
PANT_CSV_MAP = {
    "12TALIE": "p_talie",       # "1/2TALIE"
    "12SOLD": "p_sold",         # "1/2 SOLD"
    "PULPA": "p_pulpa",
    "LGPANTFARACORDON": "p_lg_pant",  # "LG PANT FARA CORDON"
}
