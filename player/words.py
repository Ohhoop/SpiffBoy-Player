"""Holds the texts of the window, in French on a computer in French and in English on the others."""

import ctypes

FRENCH = 0x0C
PRIMARY = 0x3FF

ENGLISH_TEXTS = {
    "game_language": "EN",
    "missing": "SpiffBoy and the SpiffBoy SDK have to be in {folder}",
    "mixed_save": "a save mixes names and numbers: {keys}",
    "development": "Development, {count} games",
    "production": "Games: {count}",
    "shelf": "Arrows or mouse: choose     Enter: play     F5: search again",
    "swap": "     F3: Development or Production",
    "alone": "Arrows or WASD: move     L or X: A     P or Z: B     Space: Start     Esc: shelf",
    "cabled": "Player 1: WASD, F = A, G = B, Space = Start     Player 2: arrows, L = A, P = B, Enter = Start     Esc: shelf",
    "tools": "F1: {mode}     F2: language ({language})     F5: reload     Tab: speed up     Wheel or M: volume     F12: capture",
    "one": "one console",
    "two": "two consoles on the cable",
    "crash": "Crash: {text}",
}
FRENCH_TEXTS = {
    "game_language": "FR",
    "missing": "Il faut SpiffBoy et le SpiffBoy SDK dans {folder}",
    "mixed_save": "une sauvegarde mêle des noms et des numéros : {keys}",
    "development": "Développement, {count} jeux",
    "production": "Jeux : {count}",
    "shelf": "Flèches ou souris : choisir     Entrée : jouer     F5 : chercher encore",
    "swap": "     F3 : Développement ou Production",
    "alone": "Flèches ou WASD : bouger     L ou X : A     P ou Z : B     Espace : Start     Échap : étagère",
    "cabled": "Joueur 1 : WASD, F = A, G = B, Espace = Start     Joueur 2 : flèches, L = A, P = B, Entrée = Start     Échap : étagère",
    "tools": "F1 : {mode}     F2 : langue ({language})     F5 : recharger     Tab : accélérer     Molette ou M : volume     F12 : capture",
    "one": "une console",
    "two": "deux consoles par câble",
    "crash": "Plantage : {text}",
}


def in_french():
    """Returns true on a Windows shown in French."""
    return ctypes.windll.kernel32.GetUserDefaultUILanguage() & PRIMARY == FRENCH


TEXTS = FRENCH_TEXTS if in_french() else ENGLISH_TEXTS


def say(key, **values):
    """Returns a text of the window with its values in place."""
    return TEXTS[key].format(**values)
