import pytest
import pandas as pd
import duckdb

def test_duckdb_gold_aggregation_and_pricing():
    # 1. Mock de donnees Silver nettoyees (2 lignes pour le meme utilisateur)
    mock_silver_data = [
        {"user_id": "user_001", "interaction_id": "id-1", "prompt_tokens": 100000, "completion_tokens": 200000, "total_tokens": 300000},
        {"user_id": "user_001", "interaction_id": "id-2", "prompt_tokens": 100000, "completion_tokens": 200000, "total_tokens": 300000}
    ]
    df_silver = pd.DataFrame(mock_silver_data)
    
    # 2. Application des tarifs de la config (5$ / M prompt, 15$ / M completion)
    # Total prompt = 200 000 tokens -> 1.00 $
    # Total completion = 400 000 tokens -> 6.00 $
    # Cout total attendu = 7.00 $
    cost_prompt_factor = 5.0 / 1000000.0
    cost_completion_factor = 15.0 / 1000000.0
    
    query = f"""
        SELECT 
            user_id,
            COUNT(interaction_id) as total_interactions,
            SUM(prompt_tokens) as total_prompt_tokens,
            SUM(completion_tokens) as total_completion_tokens,
            SUM(total_tokens) as total_tokens_consumed,
            ROUND(SUM(prompt_tokens) * {cost_prompt_factor} + SUM(completion_tokens) * {cost_completion_factor}, 5) as estimated_cost_usd
        FROM df_silver
        GROUP BY user_id
    """
    
    df_gold = duckdb.query(query).to_df()
    
    # 3. VERIFICATIONS EN ASSERTIOMETRIE
    assert len(df_gold) == 1
    assert df_gold.loc[0, "total_interactions"] == 2
    assert df_gold.loc[0, "total_tokens_consumed"] == 600000
    assert float(df_gold.loc[0, "estimated_cost_usd"]) == 7.00000
