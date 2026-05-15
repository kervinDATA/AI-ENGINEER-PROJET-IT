import pytest
from data.semantic_layer.catalog import execute_prepared_query

def test_semantic_layer_global_costs():
    # Verifie que la requete globale retourne bien un dictionnaire avec les cles attendues
    result = execute_prepared_query("get_system_global_costs")
    
    assert isinstance(result, dict)
    assert "global_interactions" in result
    assert "global_tokens" in result
    assert "global_cost_usd" in result
    assert result["global_interactions"] == 10  # On sait qu'on a insere 10 lignes de mock

def test_semantic_layer_invalid_query():
    # Verifie le comportement de securite si une requete n'est pas au catalogue
    result = execute_prepared_query("requete_interdite_qui_n_existe_pas")
    assert "error" in result
    assert "n'existe pas dans le catalogue" in result["error"]
