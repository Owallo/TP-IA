import copy
import logging
import json
from dataclasses import dataclass, field
from typing import List, Dict

# Configurer le niveau de log et les fichiers de sortie
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Définition du modèle Book
@dataclass
class Book:
    titre: str
    auteur: str
    ISBN: str
    annee: int
    disponible: bool

    def __post_init__(self):
        if not isinstance(self.titre, str) or not isinstance(self.auteur, str) or not isinstance(self.ISBN, str) or not isinstance(self.annee, int) or not isinstance(self.disponible, bool):
            raise TypeError('Invalid data types')

# Définition de la classe Repository pour la gestion des livres
class BookRepository:
    def __init__(self):
        self.books = {}

    def add_book(self, book: Book):
        if book.ISBN in self.books:
            logger.warning(f"Livre déjà existant : {book.titre}")
            return False
        self.books[book.ISBN] = copy.deepcopy(book)
        logger.info(f"Addition du livre : {book.titre}")
        return True

    def remove_book(self, ISBN: str):
        if ISBN not in self.books:
            logger.warning(f"Livre non existant : {ISBN}")
            return False
        del self.books[ISBN]
        logger.info(f"Suppression du livre : {ISBN}")
        return True

    def search_by_author(self, auteur: str) -> List[Book]:
        result = [book for book in self.books.values() if book.auteur == auteur]
        logger.info(f"Recherche des livres d'auteur : {auteur} ({len(result)} résultats)")
        return result

    def borrow_book(self, ISBN: str):
        if ISBN not in self.books:
            logger.warning(f"Livre non existant : {ISBN}")
            raise ValueError("Livre non existant")
        book = self.books[ISBN]
        if not book.disponible:
            logger.warning(f"Livre indisponible : {book.titre}")
            raise ValueError("Livre indisponible")
        elif book.borrowed:
            logger.warning(f"Livre déjà emprunté : {book.titre}")
            raise ValueError("Livre déjà emprunté")
        else:
            logger.info(f"Emprunt du livre : {book.titre}")
            self.books[ISBN].borrowed = True
            return book

    def return_book(self, ISBN: str):
        if ISBN not in self.books:
            logger.warning(f"Livre non existant : {ISBN}")
            raise ValueError("Livre non existant")
        book = self.books[ISBN]
        if not book.disponible:
            logger.warning(f"Livre déjà emprunté : {book.titre}")
            raise ValueError("Livre déjà emprunté")
        else:
            logger.info(f"Retour du livre : {book.titre}")
            self.books[ISBN].disponible = True
            self.books[ISBN].borrowed = False

    def list_available(self) -> List[Book]:
        result = [book for book in self.books.values() if book.disponible]
        logger.info(f"Lister les livres disponibles ({len(result)} résultats)")
        return result

# Définition de la classe Library
class Library:
    def __init__(self):
        self.repository = BookRepository()

    def add_book(self, book: Book):
        self.repository.add_book(book)

    def remove_book(self, ISBN: str):
        self.repository.remove_book(ISBN)

    def search_by_author(self, auteur: str) -> List[Book]:
        return self.repository.search_by_author(auteur)

    def borrow_book(self, ISBN: str):
        return self.repository.borrow_book(ISBN)

    def return_book(self, ISBN: str):
        self.repository.return_book(ISBN)

    def list_available(self) -> List[Book]:
        return self.repository.list_available()

# Création d'une instance de la classe Library
library = Library()

# Ajout de livres à la bibliothèque
book1 = Book("Le Petit Prince", "Antoine de Saint-Exupéry", "ISBN123", 1943, True)
library.add_book(book1)

# Emprunt du livre
borrowed_book = library.borrow_book("ISBN123")

# Sauvegarde des livres dans un fichier JSON
data = {
    'books': [book.copy() for book in library.repository.books.values()]
}
with open('libres.json', 'w') as file:
    json.dump(data, file)

# Retour du livre
library.return_book("ISBN123")

# Sauvegarde des livres dans un fichier JSON (itération)
for i, book in enumerate(library.list_available()):
    data = {
        'books': [book.copy() for book in library.repository.books.values()]
    }
    with open(f'libre_{i}.json', 'w') as file:
        json.dump(data, file)

# Recherche de livres par annee
result = library.search_by_author("Antoine de Saint-Exupéry")
for book in result:
    logger.info(book.titre)