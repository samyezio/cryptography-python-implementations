
from collections import Counter, defaultdict

def analyse_de_frequence_script(texte):
    texte = ''.join(filter(str.isalpha, texte.upper()))
    compteur = Counter(texte)
    total_lettres = sum(compteur.values())
    frequences = {lettre: (compteur[lettre] / total_lettres) * 100 for lettre in compteur}
    return dict(sorted(frequences.items(), key=lambda x: x[1], reverse=True))

def indice_de_coincidence(texte):
    texte = ''.join(filter(str.isalpha, texte.upper()))
    n = len(texte)
    freqs = Counter(texte)
    ic = sum(f * (f - 1) for f in freqs.values()) / (n * (n - 1)) if n > 1 else 0
    return ic

def kasiski_examination(texte, min_len=3):
    texte = ''.join(filter(str.isalpha, texte.upper()))
    repetitions = defaultdict(list)
    for i in range(len(texte) - min_len):
        seq = texte[i:i + min_len]
        for j in range(i + min_len, len(texte) - min_len):
            if texte[j:j + min_len] == seq:
                repetitions[seq].append(j - i)
    distances = [dist for dists in repetitions.values() for dist in dists]
    return distances

def cryptanalyse_vigenere(texte, key_length):
    texte = ''.join(filter(str.isalpha, texte.upper()))
    columns = ['' for _ in range(key_length)]
    for i, char in enumerate(texte):
        columns[i % key_length] += char

    freq_en = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
    key = ''
    for col in columns:
        col_freq = analyse_de_frequence_script(col)
        if not col_freq:
            key += '?'
            continue
        most_common = list(col_freq.keys())[0]
        shift = (ord(most_common) - ord('E')) % 26
        key += chr(ord('A') + shift)
    return key

if __name__ == "__main__":
    texte = input("Entrez le texte chiffré : ")
    print("\nAnalyse de fréquence :")
    print(analyse_de_frequence_script(texte))

    print("\nIndice de coïncidence :")
    print(indice_de_coincidence(texte))

    print("\nTest de Kasiski (distances entre répétitions) :")
    print(kasiski_examination(texte))

    try:
        key_len = int(input("\nEntrez la longueur estimée de la clé pour la cryptanalyse Vigenère : "))
        print("Clé estimée :", cryptanalyse_vigenere(texte, key_len))
    except ValueError:
        print("Longueur de clé non valide.")
