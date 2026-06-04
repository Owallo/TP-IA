import statistics

def calculate_statistics(numbers: list[float]) -> dict:
    """
    Calcul de la moyenne, médiane, écart-type, min et max d'une liste de nombres.
    
    Args:
        numbers (list): Liste de nombres.
        
    Returns:
        dict: Dictionnaire contenant les statistiques des données.
        
    Raises:
        ValueError : Si la liste est vide
        TypeError: Si la liste n'est pas une liste ou si toutes les valeurs ne sont pas numériques.
    
    Examples:
        >>> calculate_statistics([1, 2, 3])
        {'moyenne': 2.0, 'medianne': 2.0, 'ecart_type': None, 'min': 1.0, 'max': 3.0}
        >>> calculate_statistics([])
        {'moyenne': None, 'medianne': None, 'ecart_type': None, 'min': None, 'max': None}
    """
    
    # Vérifie si la liste est vide
    if len(numbers) == 0:
        raise ValueError("La liste est vide")
        
    # Vérifie si toutes les valeurs sont numériques
    try:
        statistics.mean(numbers)
    except TypeError:
        raise TypeError("Toutes les valeurs ne sont pas numériques")
    
    # Calcul de la moyenne, médiane, écart-type, min et max
    stats_dict = {
        'moyenne': statistics.mean(numbers),
        'medianne': statistics.median(numbers),
        'ecart_type': statistics.stdev(numbers) if len(numbers) > 1 else None,
        'min': min(numbers),
        'max': max(numbers)
    }
    
    return stats_dict