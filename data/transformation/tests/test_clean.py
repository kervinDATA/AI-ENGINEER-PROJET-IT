import pytest
import pandas as pd
import numpy as np
import pandas.api.types as ptypes

def test_pandas_flattening_and_cleaning():
    # 1. Creation d'un echantillon de donnees brutes simulant la zone Bronze
    mock_raw_data = [{
        "interaction_id": "123-abc",
        "user_id": "user_001",
        "timestamp": "2026-05-15T19:49:36Z",
        "prompt": "Hello IA",
        "response": "Hello Humain",
        "model": "gpt-4o",
        "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30}
    }]
    
    df = pd.DataFrame(mock_raw_data)
    
    # 2. Application de la logique d'aplatissement (identique au job principal)
    df_usage = pd.json_normalize(df["usage"])
    df_clean = pd.concat([df.drop(columns=["usage"]), df_usage], axis=1)
    
    # Conversion du timestamp
    df_clean["timestamp"] = pd.to_datetime(df_clean["timestamp"])
    
    # 3. VERIFICATIONS (ASSERTIONS)
    # Verifie que la colonne complexe 'usage' a disparu au profit des colonnes aplaties
    assert "usage" not in df_clean.columns
    assert "prompt_tokens" in df_clean.columns
    assert "completion_tokens" in df_clean.columns
    assert df_clean.loc[0, "total_tokens"] == 30
    
    # Verifie le bon typage de la date par Pandas
    assert ptypes.is_datetime64_any_dtype(df_clean["timestamp"]) or isinstance(df_clean["timestamp"].dtype, pd.core.dtypes.dtypes.DatetimeTZDtype) or df_clean["timestamp"].dtype == "datetime64[ns]"
