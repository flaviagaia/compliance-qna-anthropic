from __future__ import annotations

from pathlib import Path
from tempfile import NamedTemporaryFile

import pandas as pd


def build_policy_corpus() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "policy_id": "POL-1001",
                "policy_title": "Política de Viagens e Despesas",
                "section": "Recibos e prazos",
                "content": "Os colaboradores devem enviar recibos de viagem em até dez dias úteis após a data da despesa. Gastos acima de mil dólares exigem aprovação do gestor antes do reembolso.",
            },
            {
                "policy_id": "POL-1002",
                "policy_title": "Política de Segurança da Informação",
                "section": "Revisão de acesso privilegiado",
                "content": "Contas privilegiadas devem usar autenticação multifator e os acessos devem ser revisados trimestralmente pelo responsável do sistema.",
            },
            {
                "policy_id": "POL-1003",
                "policy_title": "Política de Risco de Terceiros",
                "section": "Onboarding de fornecedores",
                "content": "Fornecedores com acesso a dados de clientes devem concluir a diligência de segurança antes do onboarding e assinar o acordo de proteção de dados aprovado.",
            },
            {
                "policy_id": "POL-1004",
                "policy_title": "Política de Retenção de Registros",
                "section": "Documentação de clientes",
                "content": "Registros operacionais de clientes devem ser mantidos pelo prazo legal aplicável e eliminados com segurança após o término da obrigação de retenção.",
            },
        ]
    )


def ensure_policy_csv(base_dir: str | Path) -> Path:
    base_path = Path(base_dir)
    raw_dir = base_path / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    csv_path = raw_dir / "policy_corpus.csv"
    dataframe = build_policy_corpus()
    with NamedTemporaryFile("w", suffix=".csv", delete=False, dir=raw_dir, encoding="utf-8") as tmp_file:
        temp_path = Path(tmp_file.name)
    try:
        dataframe.to_csv(temp_path, index=False)
        temp_path.replace(csv_path)
    finally:
        if temp_path.exists():
            temp_path.unlink()
    return csv_path
