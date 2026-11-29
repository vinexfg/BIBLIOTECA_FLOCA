<div align="center">
  <img src="assets/logo_floca.png" alt="Biblioteca Floca" width="96" />

  # Biblioteca Floca

  **Controle de empréstimos de livros em um app desktop simples e rápido.**

  ![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
  ![Tkinter](https://img.shields.io/badge/Interface-Tkinter-0f766e?style=flat-square)
  ![Windows](https://img.shields.io/badge/Plataforma-Windows-0078D4?style=flat-square&logo=windows&logoColor=white)
  ![Licença](https://img.shields.io/badge/Licen%C3%A7a-MIT-16a34a?style=flat-square)

</div>

![Tela do Biblioteca Floca](assets/screenshot.png)

## O que ele faz

Um caderno de empréstimos que se organiza sozinho: você anota quem levou qual livro, e o app cuida de avisar o que está atrasado.

- **Cadastro de empréstimo** com nome, CPF, telefone, livro e data — com máscara e validação de CPF (dígito verificador).
- **Prazos automáticos**: passados os dias configurados, o empréstimo aparece como *Expirado*; o selo vermelho no topo e a mensagem no rodapé avisam quantos estão atrasados.
- **Renovar**: estende o prazo de um empréstimo em aberto (+dias configurados).
- **Importar CSV**: migra empréstimos de planilha, validando CPF/data.
- **Janela**: lembra tamanho e posição entre execuções.
- **Devolução**: pode ser desfeita na edição.
- **Backups**: mantém até 5 cópias rotacionadas (`.bak`, `.bak.1` ...).
- **Devolução em um clique**, com a data gravada no registro.
- **Busca** por nome, CPF, telefone ou livro, com contador de quantos registros estão visíveis, e **filtros** por Em aberto, Expirados e Devolvidos.
- **Resumo sempre à vista**: quantos empréstimos existem, quantos estão em aberto, quantos expiraram e quantos já foram devolvidos.
- **Confirmações discretas**: a última ação aparece no rodapé por alguns segundos, sem abrir outra janela.
- **Ordenação** por qualquer coluna, clicando no cabeçalho.
- **Edição** com duplo clique e menu de contexto (botão direito).
- **Exportação** de relatório em `.txt` ou `.csv`, respeitando o filtro atual.
- **Backup automático**: antes de cada gravação, o arquivo anterior vira `emprestimos.csv.bak`.
- **Tudo local**: os dados ficam em um CSV na pasta `data/`, sem servidor e sem internet.

### Atalhos

| Tecla | Ação |
| --- | --- |
| `Enter` (no campo Data) | Adicionar empréstimo |
| `Ctrl+F` | Ir para a busca |
| `Ctrl+N` | Ir para o formulário de novo empréstimo |
| `Ctrl+E` | Editar o registro selecionado |
| `Esc` | Limpar a busca |
| `F5` | Recarregar os dados do disco |
| `Delete` | Excluir o registro selecionado |
| `Enter` / duplo clique | Editar o registro selecionado |

## Como rodar

Requer **Python 3.10 ou superior** com Tkinter (já vem no instalador oficial do Windows).

```bash
python src/biblioteca_tk.py
```

Ou, sem abrir console, use o atalho **`run.vbs`** (duplo clique) — ele prefere o Python da `.venv` se ela existir. O `iniciar.pyw` faz o mesmo com `pythonw`.

Para começar com dados de exemplo:

```bash
copy data\emprestimos.sample.csv data\emprestimos.csv
```

## Onde ficam os dados

Tudo em `data/`:

| Arquivo | Para que serve |
| --- | --- |
| `emprestimos.csv` | Base de empréstimos (criada no primeiro cadastro). |
| `emprestimos.csv.bak` | Cópia da versão anterior, gerada a cada gravação. |
| `config.json` | Dias para o empréstimo expirar (criado ao salvar em **Configurações**). |
| `emprestimos.sample.csv` | Exemplo para testar. |

As colunas do CSV são:

```
nome,cpf,telefone,livro,data_emprestimo,devolvido,data_devolucao
```

As datas ficam em `DD/MM/AAAA`, `devolvido` é `1`/`0` e o arquivo é gravado em **UTF-8 com BOM**, para os acentos abrirem certos no Excel.

O prazo padrão é de **15 dias** e pode ser alterado em **Configurações** (sem reiniciar).

Para rodar com outra pasta de dados (útil em testes e capturas de tela), defina `FLOCA_DATA_DIR`:

```bash
set FLOCA_DATA_DIR=C:\caminho\para\os\dados
python src/biblioteca_tk.py
```

## Gerar o executável

```bash
pip install -r requirements.txt
python -m PyInstaller -F -w -n registro_bibliotecario --icon assets/logo_floca.ico src/biblioteca_tk.py
```

O executável sai em `dist/registro_bibliotecario.exe`; a pasta `data/` é criada ao lado dele.

## Testes

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

São 22 testes cobrindo cálculo de prazo, leitura/gravação do CSV (inclusive backup) e validação de CPF. O workflow em `.github/workflows/ci.yml` roda isso a cada push.

## Estrutura

```
src/
  app.py            # inicialização da janela
  biblioteca_tk.py  # ponto de entrada
  config.py         # caminhos e configurações
  dates.py          # prazos, formatação e comparação de datas
  storage.py        # leitura/gravação do CSV
  validators.py     # validação de CPF
  ui.py             # interface (widgets e telas)
tests/              # testes de regra de negócio
data/               # dados locais (CSV)
assets/             # logo e captura de tela
```

## Licença

MIT — veja [LICENSE](LICENSE).
