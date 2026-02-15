message = input("Entrez le message a chiffrer : ")
substitution_table = {
    "A": "Q",
    "a": "q",
    "B": "W",
    "b": "w",
    "C": "E",
    "c": "e",
    "D": "R",
    "d": "r",
    "E": "T",
    "e": "t",
    "F": "Y",
    "f": "y",
    "G": "U",
    "g": "u",
    "H": "I",
    "h": "i",
    "I": "O",
    "i": "o",
    "J": "P",
    "j": "p",
    "K": "A",
    "k": "a",
    "L": "S",
    "l": "s",
    "M": "D",
    "m": "d",
    "N": "F",
    "n": "f",
    "O": "G",
    "o": "g",
    "P": "H",
    "p": "h",
    "Q": "J",
    "q": "j",
    "R": "K",
    "r": "k",
    "S": "Z",
    "s": "z",
    "T": "X",
    "t": "x",
    "U": "C",
    "u": "c",
    "V": "V",
    "v": "v",
    "W": "B",
    "w": "b",
    "X": "N",
    "x": "n",
    "Y": "L",
    "y": "l",
    "Z": "M",
    "z": "m"
}


i=0
message_chiffre = ""
for i in range(len(message)):
    lettre = message[i]
    if lettre in substitution_table:
       letrre_chiffre = substitution_table[lettre]
       message_chiffre += letrre_chiffre
    else:
        message_chiffre += lettre
print(message_chiffre)
