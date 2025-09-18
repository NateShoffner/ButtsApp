MORSE = {
    "A": ".-",
    "B": "-...",
    "C": "-.-.",
    "D": "-..",
    "E": ".",
    "F": "..-.",
    "G": "--.",
    "H": "....",
    "I": "..",
    "J": ".---",
    "K": "-.-",
    "L": ".-..",
    "M": "--",
    "N": "-.",
    "O": "---",
    "P": ".--.",
    "Q": "--.-",
    "R": ".-.",
    "S": "...",
    "T": "-",
    "U": "..-",
    "V": "...-",
    "W": ".--",
    "X": "-..-",
    "Y": "-.--",
    "Z": "--..",
    "0": "-----",
    "1": ".----",
    "2": "..---",
    "3": "...--",
    "4": "....-",
    "5": ".....",
    "6": "-....",
    "7": "--...",
    "8": "---..",
    "9": "----.",
    ".": ".-.-.-",
    ",": "--..--",
    "?": "..--..",
    "'": ".----.",
    "!": "-.-.--",
    "/": "-..-.",
    "(": "-.--.",
    ")": "-.--.-",
    "&": ".-...",
    ":": "---...",
    ";": "-.-.-.",
    "=": "-...-",
    "+": ".-.-.",
    "-": "-....-",
    "_": "..--.-",
    '"': ".-..-.",
    "$": "...-..-",
    "@": ".--.-.",
    " ": "/",  # word separator
}


def to_morse(text: str) -> str:
    words = text.upper().split(" ")
    morse_words = []
    for word in words:
        codes = [MORSE.get(ch) for ch in word if MORSE.get(ch)]
        morse_words.append(" ".join(codes))
    return "   ".join(morse_words)  # 3 spaces between words


def from_morse(morse_code: str) -> str:
    reverse_map = {v: k for k, v in MORSE.items()}
    words = morse_code.strip().split("   ")  # 3 spaces between words
    decoded_words = []
    for word in words:
        chars = [
            reverse_map.get(code) for code in word.split(" ") if reverse_map.get(code)
        ]
        decoded_words.append("".join(chars))
    return " ".join(decoded_words)
