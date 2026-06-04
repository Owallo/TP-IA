"""
Modèles Pydantic pour la validation de commandes e-commerce.
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from enum import Enum
from typing import List

from pydantic import (
    UUID4,
    BaseModel,
    EmailStr,
    Field,
    field_validator,
    model_validator,
    computed_field,
)


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class OrderStatus(str, Enum):
    PENDING    = "pending"
    PROCESSING = "processing"
    SHIPPED    = "shipped"
    DELIVERED  = "delivered"


# ─────────────────────────────────────────────
# 1. Address
# ─────────────────────────────────────────────

class Address(BaseModel):
    rue: str = Field(..., min_length=3, max_length=200, examples=["12 rue de la Paix"])
    ville: str = Field(..., min_length=1, max_length=100, examples=["Paris"])
    code_postal: str = Field(..., examples=["75001"])
    pays: str = Field(..., min_length=2, max_length=100, examples=["France"])

    @field_validator("code_postal")
    @classmethod
    def validate_code_postal(cls, v: str) -> str:
        """Code postal français : exactement 5 chiffres."""
        v = v.strip()
        if not re.fullmatch(r"\d{5}", v):
            raise ValueError(
                f"Code postal invalide '{v}' — doit contenir exactement 5 chiffres (ex: 75001)."
            )
        return v

    @field_validator("ville", "pays")
    @classmethod
    def no_digits_in_name(cls, v: str) -> str:
        """Ville et pays ne doivent pas contenir de chiffres."""
        if any(c.isdigit() for c in v):
            raise ValueError("La ville et le pays ne doivent pas contenir de chiffres.")
        return v.strip().title()


# ─────────────────────────────────────────────
# 2. Product
# ─────────────────────────────────────────────

class Product(BaseModel):
    id: int = Field(..., gt=0, examples=[1])
    nom: str = Field(..., min_length=1, max_length=200, examples=["Laptop Pro 15"])
    prix: Decimal = Field(..., gt=0, decimal_places=2, examples=[999.99])
    quantite: int = Field(..., ge=0, examples=[2])

    @field_validator("prix", mode="before")
    @classmethod
    def round_prix(cls, v) -> Decimal:
        """Arrondit le prix à 2 décimales."""
        d = Decimal(str(v))
        return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    @field_validator("nom")
    @classmethod
    def clean_nom(cls, v: str) -> str:
        return v.strip()

    @property
    def subtotal(self) -> Decimal:
        return self.prix * self.quantite


# ─────────────────────────────────────────────
# 3. Order
# ─────────────────────────────────────────────

class Order(BaseModel):
    order_id: UUID4 = Field(default_factory=uuid.uuid4, examples=["550e8400-e29b-41d4-a716-446655440000"])
    customer_email: EmailStr = Field(..., examples=["client@example.com"])
    shipping_address: Address
    items: List[Product] = Field(..., min_length=1)
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # ── Champ calculé automatiquement ──
    @computed_field  # type: ignore[misc]
    @property
    def total(self) -> Decimal:
        """Calcule le total = Σ(prix × quantité) pour chaque item."""
        result = sum(item.subtotal for item in self.items)
        return Decimal(str(result)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    # ── Validations cross-champs ──
    @model_validator(mode="after")
    def validate_active_items(self) -> Order:
        """Au moins un item doit avoir une quantité > 0."""
        if all(item.quantite == 0 for item in self.items):
            raise ValueError("La commande doit contenir au moins un article avec une quantité > 0.")
        return self

    @model_validator(mode="after")
    def no_duplicate_product_ids(self) -> Order:
        """Les IDs produits doivent être uniques dans la commande."""
        ids = [item.id for item in self.items]
        if len(ids) != len(set(ids)):
            raise ValueError("Chaque produit doit apparaître une seule fois dans la commande.")
        return self


# ─────────────────────────────────────────────
# Démonstration
# ─────────────────────────────────────────────

def separator(title: str) -> None:
    print(f"\n{'─' * 55}")
    print(f"  {title}")
    print('─' * 55)


def run_demo() -> None:

    # ══════════════════════════════════════════
    # CAS VALIDES
    # ══════════════════════════════════════════
    separator("✅  CAS VALIDES")

    # --- Commande complète valide ---
    order = Order(
        customer_email="marie.dupont@example.com",
        shipping_address=Address(
            rue="42 avenue des Champs-Élysées",
            ville="paris",          # → normalisé en "Paris"
            code_postal="75008",
            pays="france",          # → normalisé en "France"
        ),
        items=[
            Product(id=1, nom="  Laptop Pro 15  ", prix="1299.999", quantite=1),  # arrondi + strip
            Product(id=2, nom="Souris sans fil",   prix=29.99,      quantite=3),
            Product(id=3, nom="Clé USB 64 Go",     prix=12.50,      quantite=0),  # quantité 0 OK seul
        ],
    )
    print(f"\n[Commande valide]")
    print(f"  order_id  : {order.order_id}")
    print(f"  email     : {order.customer_email}")
    print(f"  ville     : {order.shipping_address.ville}")   # normalisé
    print(f"  pays      : {order.shipping_address.pays}")    # normalisé
    print(f"  items     : {len(order.items)} produit(s)")
    print(f"  total     : {order.total} €")   # 1300.00 + 89.97 + 0.00
    print(f"  status    : {order.status}")
    print(f"  created   : {order.created_at}")

    # Détail par item
    for item in order.items:
        print(f"    └─ [{item.id}] {item.nom!r:25s} {item.prix} × {item.quantite} = {item.subtotal} €")

    # ══════════════════════════════════════════
    # CAS INVALIDES
    # ══════════════════════════════════════════
    separator("❌  CAS INVALIDES")

    invalid_cases = [
        (
            "Code postal non numérique",
            lambda: Address(rue="1 rue Test", ville="Lyon", code_postal="7500A", pays="France"),
        ),
        (
            "Code postal trop court (4 chiffres)",
            lambda: Address(rue="1 rue Test", ville="Lyon", code_postal="7500", pays="France"),
        ),
        (
            "Ville avec des chiffres",
            lambda: Address(rue="1 rue Test", ville="Paris75", code_postal="75001", pays="France"),
        ),
        (
            "Prix négatif",
            lambda: Product(id=1, nom="Produit", prix=-5.00, quantite=1),
        ),
        (
            "Prix = 0",
            lambda: Product(id=1, nom="Produit", prix=0, quantite=1),
        ),
        (
            "Quantité négative",
            lambda: Product(id=1, nom="Produit", prix=10.00, quantite=-1),
        ),
        (
            "Email invalide",
            lambda: Order(
                customer_email="pas-un-email",
                shipping_address=Address(rue="1 rue A", ville="Paris", code_postal="75001", pays="France"),
                items=[Product(id=1, nom="Item", prix=10, quantite=1)],
            ),
        ),
        (
            "Liste d'items vide",
            lambda: Order(
                customer_email="test@example.com",
                shipping_address=Address(rue="1 rue A", ville="Paris", code_postal="75001", pays="France"),
                items=[],
            ),
        ),
        (
            "Tous les items à quantité 0",
            lambda: Order(
                customer_email="test@example.com",
                shipping_address=Address(rue="1 rue A", ville="Paris", code_postal="75001", pays="France"),
                items=[Product(id=1, nom="Item", prix=10, quantite=0)],
            ),
        ),
        (
            "IDs produits en double",
            lambda: Order(
                customer_email="test@example.com",
                shipping_address=Address(rue="1 rue A", ville="Paris", code_postal="75001", pays="France"),
                items=[
                    Product(id=1, nom="Item A", prix=10, quantite=1),
                    Product(id=1, nom="Item B", prix=20, quantite=1),  # même id !
                ],
            ),
        ),
        (
            "Statut inexistant",
            lambda: Order(
                customer_email="test@example.com",
                shipping_address=Address(rue="1 rue A", ville="Paris", code_postal="75001", pays="France"),
                items=[Product(id=1, nom="Item", prix=10, quantite=1)],
                status="cancelled",  # type: ignore
            ),
        ),
    ]

    from pydantic import ValidationError

    for label, factory in invalid_cases:
        try:
            factory()
            print(f"\n  [{label}]\n    ⚠️  Aucune erreur levée — comportement inattendu !")
        except ValidationError as exc:
            errors = exc.errors()
            print(f"\n  [{label}]")
            for err in errors:
                loc = " → ".join(str(l) for l in err["loc"])
                print(f"    ✗ {loc} : {err['msg']}")
    test_valid_order()

"""
Tests de validation des modèles e-commerce.
"""

from decimal import Decimal

import pytest
from pydantic import ValidationError


# ── Fixtures réutilisables ────────────────────────────────────────────────────

VALID_ADDRESS = {
    "rue": "123 Rue de la Paix",
    "ville": "Paris",
    "code_postal": "75001",
    "pays": "France",
}

VALID_ITEMS = [
    {"id": 1, "nom": "Laptop", "prix": 999.99, "quantite": 1},
    {"id": 2, "nom": "Souris", "prix": 29.99,  "quantite": 2},
]


# ── Tests valides ─────────────────────────────────────────────────────────────

def test_valid_order():
    """Test avec des données valides."""
    order_data = {
        "customer_email": "client@example.com",
        "shipping_address": VALID_ADDRESS,
        "items": VALID_ITEMS,
        "status": "pending",
    }
    order = Order(**order_data)

    expected = Decimal("999.99") + (Decimal("29.99") * 2)
    assert order.total == expected
    assert order.customer_email == "client@example.com"
    assert order.status == OrderStatus.PENDING
    assert len(order.items) == 2
    print(f"\n✅ Commande valide — total : {order.total} €")


def test_valid_address():
    """Adresse valide avec normalisation automatique."""
    addr = Address(rue="5 rue Test", ville="lyon", code_postal="69001", pays="france")
    assert addr.ville == "Lyon"    # normalisé en Title case
    assert addr.pays  == "France"
    print(f"\n✅ Adresse normalisée : {addr.ville}, {addr.pays}")


def test_valid_product():
    """Produit avec prix arrondi automatiquement."""
    p = Product(id=1, nom="  Clavier  ", prix="49.999", quantite=3)
    assert p.prix    == Decimal("50.00")   # arrondi
    assert p.nom     == "Clavier"          # strip
    assert p.subtotal == Decimal("150.00")
    print(f"\n✅ Produit valide — sous-total : {p.subtotal} €")


def test_total_computed_automatically():
    """Le total est recalculé à partir des items, jamais saisi manuellement."""
    order = Order(
        customer_email="test@example.com",
        shipping_address=VALID_ADDRESS,
        items=[
            {"id": 1, "nom": "A", "prix": "10.00", "quantite": 3},  # 30.00
            {"id": 2, "nom": "B", "prix": "5.50",  "quantite": 2},  # 11.00
        ],
    )
    assert order.total == Decimal("41.00")
    print(f"\n✅ Total calculé automatiquement : {order.total} €")


# ── Tests invalides — email ───────────────────────────────────────────────────

def test_invalid_email():
    """Test avec email invalide."""
    with pytest.raises(ValidationError) as exc:
        Order(
            customer_email="invalid-email",   # ← pas d'@
            shipping_address=VALID_ADDRESS,
            items=VALID_ITEMS,
        )
    assert "customer_email" in str(exc.value)
    print(f"\n✅ Erreur attendue email : {exc.value.errors()[0]['msg']}")


def test_email_missing_domain():
    """Email sans domaine."""
    with pytest.raises(ValidationError):
        Order(
            customer_email="user@",
            shipping_address=VALID_ADDRESS,
            items=VALID_ITEMS,
        )


# ── Tests invalides — code postal ─────────────────────────────────────────────

def test_invalid_postal_code_letters():
    """Code postal avec des lettres."""
    with pytest.raises(ValidationError) as exc:
        Order(
            customer_email="test@example.com",
            shipping_address={**VALID_ADDRESS, "code_postal": "ABC"},
            items=VALID_ITEMS,
        )
    assert "code_postal" in str(exc.value)
    print(f"\n✅ Erreur attendue code postal : {exc.value.errors()[0]['msg']}")


def test_invalid_postal_code_too_short():
    """Code postal trop court (4 chiffres)."""
    with pytest.raises(ValidationError) as exc:
        Address(**{**VALID_ADDRESS, "code_postal": "7500"})
    assert "code_postal" in str(exc.value)


def test_invalid_postal_code_too_long():
    """Code postal trop long (6 chiffres)."""
    with pytest.raises(ValidationError) as exc:
        Address(**{**VALID_ADDRESS, "code_postal": "750011"})
    assert "code_postal" in str(exc.value)


# ── Tests invalides — prix ────────────────────────────────────────────────────

def test_negative_price():
    """Test avec prix négatif."""
    with pytest.raises(ValidationError) as exc:
        Product(id=1, nom="Test", prix=-10, quantite=1)
    assert "prix" in str(exc.value)
    print(f"\n✅ Erreur attendue prix négatif : {exc.value.errors()[0]['msg']}")


def test_zero_price():
    """Prix à zéro interdit."""
    with pytest.raises(ValidationError) as exc:
        Product(id=1, nom="Test", prix=0, quantite=1)
    assert "prix" in str(exc.value)


# ── Tests invalides — items ───────────────────────────────────────────────────

def test_empty_items():
    """Test avec liste d'items vide."""
    with pytest.raises(ValidationError) as exc:
        Order(
            customer_email="test@example.com",
            shipping_address=VALID_ADDRESS,
            items=[],
        )
    assert "items" in str(exc.value)
    print(f"\n✅ Erreur attendue items vide : {exc.value.errors()[0]['msg']}")


def test_all_items_zero_quantity():
    """Tous les items à quantité 0 — model_validator cross-champs."""
    with pytest.raises(ValidationError) as exc:
        Order(
            customer_email="test@example.com",
            shipping_address=VALID_ADDRESS,
            items=[{"id": 1, "nom": "X", "prix": 10, "quantite": 0}],
        )
    assert "quantité" in str(exc.value)
    print(f"\n✅ Erreur attendue quantités toutes à 0")


def test_duplicate_product_ids():
    """Deux items avec le même id produit."""
    with pytest.raises(ValidationError) as exc:
        Order(
            customer_email="test@example.com",
            shipping_address=VALID_ADDRESS,
            items=[
                {"id": 1, "nom": "A", "prix": 10, "quantite": 1},
                {"id": 1, "nom": "B", "prix": 20, "quantite": 1},  # doublon !
            ],
        )
    assert "produit" in str(exc.value)
    print(f"\n✅ Erreur attendue IDs dupliqués")


# ── Tests invalides — status ──────────────────────────────────────────────────

def test_invalid_status():
    """Statut hors enum."""
    with pytest.raises(ValidationError) as exc:
        Order(
            customer_email="test@example.com",
            shipping_address=VALID_ADDRESS,
            items=VALID_ITEMS,
            status="cancelled",   # inexistant
        )
    assert "status" in str(exc.value)
    print(f"\n✅ Erreur attendue statut invalide")


# ── Tests invalides — quantité ────────────────────────────────────────────────

def test_negative_quantity():
    """Quantité négative interdite."""
    with pytest.raises(ValidationError) as exc:
        Product(id=1, nom="Test", prix=10, quantite=-1)
    assert "quantite" in str(exc.value)


# ── Tests invalides — ville/pays ──────────────────────────────────────────────

def test_ville_with_digits():
    """Ville contenant des chiffres."""
    with pytest.raises(ValidationError) as exc:
        Address(**{**VALID_ADDRESS, "ville": "Paris75"})
    assert "ville" in str(exc.value)

if __name__ == "__main__":
    run_demo()