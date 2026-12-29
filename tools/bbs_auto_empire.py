"""bbs_auto_empire.py: rules for tools/bbs_auto.py: from the BBS's main prompt
into Empire, and an answer for the prompts of a year, buying and attacking
nothing. Give it last, after a file of your own with what you're testing:

    tools/bbs_auto.py mine.py tools/bbs_auto_empire.py
"""
Q = {
    # R, a module, at the BBS's main prompt; back there, stop
    r'main:': ['R\r', None], r'which class': ['3\r'], r'run: i\.$': ['EMPIRE\r'],
    r'device, drive': ['\r'], r'value for mm': ['\r'],
    r'read empire wall': ['N'], r'add your words': ['N'],
    # the menu: one year, then quit
    r'your command, (lord|prince|king|emperor)': ['P\r', 'Q\r'],
    r'give them how many|give how many': ['\r'], r'b\)uy.*c\)ontinue': ['C\r'],
    r'which investment': ['0\r'], r'buy how many': ['0\r'],
    r'colony trip': ['N'], r'sail to your island': ['N'],
    r'attack whom': ['0\r'], r'battle command': ['4\r'], r'are you sure': ['Y'],
    r'quest.*1-9|0=none\) >>': ['0\r'],
    r'dbg': ['\r'],             # Dbg on: Return, as if it were off
    r'play empire again': ['N'], r"haven't you had": ['N'],
    r'more\?': ['Y'], r'any key': [' '],
}
