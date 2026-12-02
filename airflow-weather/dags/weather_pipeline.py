
from datetime import datetime, timedelta

import pandas as pd

from airflow.sdk import DAG
from airflow.providers.standard.operators.python import PythonOperator

from src.extract import extraire_toutes_les_villes
from src.transform import transformer
from src.quality import verifier_qualite
from src.load import (
    charger_parquet,
    charger_postgres,
    charger_csv,
)
from src.config import PROCESSED_DIR


# --------------------------------
# 1. Fonction de transformation
# --------------------------------

def transformer_et_sauvegarder():

    df = transformer()

    if df is None or df.empty:
        raise ValueError("Aucune donnee a transformer")

    # Sauvegarder le DataFrame en Parquet
    charger_parquet(df)

# --------------------------------
# 2. Fonction de contrôle qualité
# --------------------------------

def controle_qualite():
    chemin = PROCESSED_DIR / "meteo.parquet"
    df = pd.read_parquet(chemin)

    erreurs = verifier_qualite(df)

    if erreurs:
        raise ValueError(
            "Échec du contrôle qualité : " + "; ".join(erreurs)
        )


# --------------------------------
# 2. Fonction de chargement PostgreSQL
# --------------------------------

def charger_dans_postgres():

    chemin = PROCESSED_DIR / "meteo.parquet"

    df = pd.read_parquet(chemin)

    charger_postgres(df)


# --------------------------------
# 3. Fonction de chargement CSV
# --------------------------------

def charger_dans_csv():

    chemin = PROCESSED_DIR / "meteo.parquet"

    df = pd.read_parquet(chemin)

    charger_csv(df)


# --------------------------------
# 4. Configuration du DAG
# --------------------------------

default_args = {
    "owner": "hajar",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


with DAG(
    dag_id="weather_pipeline",

    default_args=default_args,

    description="Pipeline de donnees meteorologiques",

    start_date=datetime(2026, 11, 9),

    schedule="@daily",

    catchup=False,

    tags=["weather", "data-engineering"],

) as dag:

    # Tache 1 : Extraction
    extraction = PythonOperator(
        task_id="extraction",
        python_callable=extraire_toutes_les_villes,
    )

    # Tache 2 : Transformation et sauvegarde Parquet
    transformation = PythonOperator(
        task_id="transformation",
        python_callable=transformer_et_sauvegarder,
    )
    # Tache 2.1 : Controle Qualite
    controle_qualite_task = PythonOperator( 
        
        task_id="controle_qualite",
        python_callable=controle_qualite,
    )

    # Tache 3 : Chargement PostgreSQL
    chargement_postgres = PythonOperator(
        task_id="chargement_postgres",
        python_callable=charger_dans_postgres,
    )

    # Tache 4 : Chargement CSV
    chargement_csv = PythonOperator(
        task_id="chargement_csv",
        python_callable=charger_dans_csv,
    )


    # Definition des dependances

    extraction >> transformation

    transformation >> controle_qualite_task

    controle_qualite_task >> [
        chargement_postgres,
        chargement_csv
    ]
