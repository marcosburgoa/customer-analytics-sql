"""Ações recomendadas por segmento (texto de negócio). Os números vêm das tabelas SQL, não daqui."""

ORDEM = ["Campeões", "Fiéis", "Potenciais", "Precisam de atenção", "Em risco", "Hibernando", "Perdidos"]

DESCRICAO = {
    "Campeões": "Compram muito e compraram há pouco tempo. São o coração da receita.",
    "Fiéis": "Compram com frequência, mas a última compra já não é tão recente.",
    "Potenciais": "Compraram recentemente, mas ainda poucas vezes. Podem virar fiéis.",
    "Precisam de atenção": "Compra recente de ritmo médio e pouca frequência: estão esfriando.",
    "Em risco": "Já compraram bastante, mas sumiram. A maioria parou há mais de um ano.",
    "Hibernando": "Poucas compras, mas de alto valor (ticket alto, classes A e B1). Estão parados.",
    "Perdidos": "Pouca receita, pouca frequência e sem compra há muito tempo.",
}

ACOES = {
    "Campeões": dict(
        acao="Proteger e reconhecer: benefícios exclusivos, acesso antecipado e atendimento prioritário. Não dar desconto geral.",
        indicador="Taxa de retenção de 12 meses do segmento",
        limite="Quem já compra muito tem pouco a ganhar com promoção; o risco é gastar margem à toa.",
    ),
    "Fiéis": dict(
        acao="Lembrar de voltar no ritmo habitual: aviso de recompra e oferta de categoria complementar.",
        indicador="Queda no intervalo médio entre compras",
        limite="Segmento pequeno; o ganho absoluto é limitado.",
    ),
    "Potenciais": dict(
        acao="Acelerar o segundo e o terceiro pedido: oferta de recompra em até 30 dias e convite ao programa de fidelidade.",
        indicador="% que chega a 4 ou mais compras em 12 meses",
        limite="Com os dados atuais não dá para separar quem é novo de quem é ocasional.",
    ),
    "Precisam de atenção": dict(
        acao="Contato preventivo antes de virarem 'em risco': lembrete por app ou WhatsApp, com oferta leve.",
        indicador="% que volta a comprar em 60 dias",
        limite="Testar com grupo de controle; sem isso não se sabe se a compra viria de qualquer forma.",
    ),
    "Em risco": dict(
        acao="Campanha de reativação com grupo de controle: começar pelos que pararam há menos tempo e pelos de maior valor histórico.",
        indicador="% reativado em 90 dias e receita recuperada, contra o grupo de controle",
        limite="A maioria parou há mais de um ano: a chance de retorno é menor do que a de quem parou há pouco.",
    ),
    "Hibernando": dict(
        acao="Abordagem personalizada e de baixo volume (app e site): lançamentos de alto valor e contato direto da loja.",
        indicador="Receita recuperada por cliente contatado",
        limite="São poucos clientes, mas de ticket alto; o custo por contato precisa ser baixo.",
    ),
    "Perdidos": dict(
        acao="Não investir em reativação individual. Uma mensagem automática de baixo custo, no máximo.",
        indicador="Custo por cliente reativado",
        limite="Pouca receita histórica; o retorno esperado é baixo.",
    ),
}
