from sly import Lexer

class lexer(Lexer):
    tokens = {
        HEADER, SAAR_SAAR, WORST_FELLOWS_SAY, SAAR_IF, THEN_SAAR,
        SIMPLY_SIMPLY, DO, BUMRAH_DEFINES, SAAR_BHEJO, KEYWORDS,
        STRING, FLOAT, INT, PLUS, MINUS, DIVIDE, TIMES, MOD,
        LPAREN, RPAREN, LBRACE, RBRACE, LT, LE, GT, GE, EQ, EQEQ, NE,
        COLON, COMMA, AUR, YA
    }
    
    literals = {',', ';'}

    # Regex matching for your tokens
    HEADER = r'Saar saar saar\s+everybody keep your phones on silent mode\s+and inside the bag'
    WORST_FELLOWS_SAY = r'worst\s+fellows\s+say'
    SAAR_SAAR = r'Saar!\s*Saar!'
    SAAR_IF = r'saar\s+if'
    THEN_SAAR = r'then\s+saar'
    SIMPLY_SIMPLY = r'simply\s+simply'
    BUMRAH_DEFINES = r'bumrah\s+defines'
    SAAR_BHEJO = r'saar\s+bhejo'
    DO = r'\bdo\b'

    FLOAT = r'(((\d+\.\d*)|(\.\d+))([eE][+-]?\d+)?)|(\d+[eE][+-]?\d+)'
    INT = r'(0x[0-9ABCDEF]+)|(0b[01]+)|(0o[0-5]+)|\d+'

    ignore = ' \t\r'
    
    @_(r'\n')
    def newline(self, t):
        self.lineno += 1

    KEYWORDS = r'[a-zA-Z_][a-zA-Z0-9_]*'
    KEYWORDS['aur'] = AUR
    KEYWORDS['ya'] = YA
    
    STRING = r'(\".*?\")|(\'.*?\')'
    GE = r'>='
    GT = r'>'
    LE = r'<='
    LT = r'<'
    NE = r'!='
    EQEQ = r'=='
    EQ = r'='
    LBRACE = r'\{'
    RBRACE = r'\}'
    LPAREN = r'\('
    RPAREN = r'\)'
    PLUS = r'\+'
    MINUS = r'-'
    TIMES = r'\*'
    DIVIDE = r'/'
    MOD = r'%'
    COLON = r':'
    COMMA = r','

    @_(r'#.*')
    def COMMENT(self, t):
        pass

    def error(self, t):
        print(f'Guru Compilation Error: Unexpected token {t.value[0]} at line {self.lineno}')
        exit()
      
