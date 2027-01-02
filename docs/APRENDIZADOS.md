# Aprendizados: customer-analytics-sql

Cinco lições para fixar depois de ler o projeto. O porquê técnico de cada escolha está em `docs/specs/decisoes.md`.

1. **SQL faz a análise; o Python só desenha.** NTILE, agregações e junções resolvem o RFM inteiro. Aprender SQL a fundo rende mais do que decorar funções de pandas.
2. **Toda consulta merece uma validação que deve dar zero.** As validações em SQL procuram linhas que não deveriam existir. Se o resultado não é zero, há um erro nos dados ou na lógica.
3. **Segmentar descreve o passado, não prevê o futuro.** RFM diz quem comprou quando e quanto. Para saber quem vai parar de comprar seria preciso um modelo, como no projeto de churn.
4. **Teste a sensibilidade das suas escolhas.** Mudar a data de referência muda os segmentos. Medir quanto muda mostra o quanto confiar neles.
5. **Campanha sem grupo de controle não prova nada.** O grupo Em risco tem o maior potencial, mas só um experimento com controle mede o efeito real.

Termos desconhecidos? Procure em [`GLOSSARIO.md`](GLOSSARIO.md).
