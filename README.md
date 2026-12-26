# APEX SSD Cleaner

Análise de armazenamento, limpeza de temporários e busca dos maiores arquivos no Windows.

## Como executar

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    python app.py

## Segurança

- Só apaga arquivos das pastas Temp que não são modificados há mais de 24h.
- Pede confirmação antes; a exclusão é permanente.
- Não segue links nem junções.
- Sem permissão de administrador, parte de Windows\Temp é ignorada.

## Tecnologias

Python • CustomTkinter • Windows
