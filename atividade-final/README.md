# Motor de descontos e limite de gastos

Decisões das lacunas do enunciado:

- Limite mensal padrão: **R$ 1.000,00**.
- Uma despesa que ultrapassa o limite é rejeitada integralmente com `ValueError`; ela não é persistida.
- As faixas do `TieredCashbackStrategy` são `< R$ 100,00` (0%), `R$ 100,00` a `< R$ 500,00` (2%) e `>= R$ 500,00` (5%). O valor exatamente no limite pertence à faixa superior.
- O repositório de produção é `src.repository.PostgresRepository`; os testes usam `InMemoryRepository` como test double. Não há SQLite.
- Foram incluídos seis cenários de borda: zero, negativo, valor exato do limite mensal, ultrapassagem sem persistência, estorno idempotente e mudança de mês.

## Execução dos testes

Na raiz do repositório, instale as dependências e execute:

```text
cd atividade-final
pip install -e ".[test]"
pytest -q
```

## Maior bug resolvido

O principal bug foi tratar o valor exatamente no limite de uma faixa de
cashback como pertencente à faixa anterior. A regra foi corrigida para que
R$ 100,00 receba 2% e R$ 500,00 receba 5%, sempre usando o percentual da faixa
superior nos pontos de transição. O comportamento é coberto por
`test_transition_value_uses_upper_tier`.

O PostgreSQL deve conter uma tabela `ledger_entries` com as colunas `id`, `description`, `amount`, `benefit`, `occurred_on` e `reversed`. A conexão é fornecida ao `PostgresRepository` por uma factory, mantendo SQL fora de `AccountLedger`.
