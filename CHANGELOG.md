# Changelog

## 2026-11-29
- Renovar empréstimo (+dias do prazo), importar CSV, geometria da janela persistente, desfazer devolução na edição e rotação de até 5 backups.

## 2026-11-28
- Interface renovada: cabeçalho com logo e faixa em degradê, tabela mais legível.
- Formulário compactado (data e ações na mesma linha) e busca/ações de devolução e exclusão levadas para a barra da lista, ganhando altura para a tabela.
- Tabela sem moldura nativa, com realce da linha sob o mouse e scrollbar fina; status virou "Em aberto"/"Expirado"/"Devolvido" com bolinha colorida.
- Aviso de atrasos virou selo clicável no topo (aplica o filtro Expirados) em vez da janela que travava a abertura; mensagem discreta no rodapé.
- README com captura de tela atualizada e comando do PyInstaller incluindo o ícone.
- Aviso de atraso virou um selo no cabeçalho, e o rodapé ganhou um cartão de devolvidos.
- Formulário e busca reorganizados: botão "Hoje" ao lado da data, "Limpar campos" à direita e contador de resultados.
- Mensagem discreta de confirmação no rodapé e novo estado vazio explicando o próximo passo.
- Atalhos `Ctrl+N` e `Ctrl+E`, e a variável `FLOCA_DATA_DIR` para usar outra pasta de dados.
- Empréstimos expiram em 15 dias por padrão (a configuração local saiu do versionamento).
- CSV gravado em UTF-8 com BOM: acentos corretos ao abrir no Excel.
- Janela nítida em telas com escala acima de 100%.
- Aviso claro quando o CSV está aberto no Excel e a gravação falha, sem perder o que já estava salvo.
- README reescrito, com captura de tela e instruções corretas de execução.

## 2026-02-06
- Added search and return tracking.
- Switched date format to DD/MM/AAAA.
- Added phone field.
- Improved UI styling.
- Organized project structure and build support.
