# Roteiro da apresentação (10 minutos, duas pessoas)

Este é o texto da fala, parte por parte. Não precisa ler palavra por palavra: as frases em negrito são as que importam, o resto cada um conta do seu jeito.

O sistema usa quatro padrões: **Repository, State, Strategy e Observer**. É só isso que precisa lembrar.

A pessoa 1 explica **o que está dentro do hexágono** (organização, regras e portas). A pessoa 2 explica **o que está em volta** (adaptadores, o caminho de um clique) e faz a demonstração.

| Quem | Parte | Tempo |
|---|---|---|
| Pessoa 1 | 1. Como o código está organizado | 1 min |
| Pessoa 1 | 2. A locação e seus estados | 1 min 30 s |
| Pessoa 1 | 3. O preço | 1 min |
| Pessoa 1 | 4. As portas e os serviços | 1 min 30 s |
| Pessoa 2 | 5. Os adaptadores e a ligação | 1 min |
| Pessoa 2 | 6. O caminho de um clique | 1 min |
| Pessoa 2 | 7. Demonstração | 2 min 30 s |
| Pessoa 2 | 8. Testes e fechamento | 30 s |
| | **Total** | **10 min (5 + 5)** |

## Antes de começar

Deixe aberto:

1. O hexágono: `docs/arquitetura/hexagono.svg` no navegador.
2. O editor com a pasta `locadora/` aberta.
3. A API rodando num terminal visível (`uv run python -m locadora`). É ali que aparecem os e-mails.
4. O frontend: `http://localhost:5173`.
5. Os diagramas C4: `http://localhost:8081/workspace/1/diagrams`.

Reinicie a API logo antes, para começar com os dados de exemplo limpos.

---

# Pessoa 1: dentro do hexágono (5 minutos)

## 1. Como o código está organizado (1 minuto)

**Mostrar:** o hexágono e, ao lado, a árvore de pastas do editor.

> "Vou mostrar como o código ficou organizado. O desenho e as pastas têm a mesma forma.
>
> A pasta **`core`** é o centro do hexágono. Dentro dela ficam **`dominio`**, com as entidades e as regras; **`porta`**, com as interfaces; e **`servico`**, com os casos de uso.
>
> A pasta **`adaptador`** é o anel de fora. Ela se divide em **`entrada`**, que é quem chama o sistema (a API REST e um agendador), e **`saida`**, que é quem o sistema chama (banco, e-mail, pagamento, redes sociais).
>
> A regra que seguimos: **nada dentro de `core` importa FastAPI, SQLAlchemy ou qualquer biblioteca de fora.** O core é Python puro."

## 2. A locação e seus estados (1 minuto e meio)

**Mostrar:** `core/dominio/locacao.py`.

Mostre os métodos `adicionar_jogo`, `pagar`, `devolver` e `cancelar`:

> "Esta é a `Locacao`. Repare que ela **não tem nenhum `if status == ...`**. Cada operação é repassada para um objeto de estado. Isso é o padrão **State**."

Desça até as classes `EstadoAberta`, `EstadoPaga`, `EstadoDevolvida` e `EstadoCancelada`:

> "São quatro estados. **Só a locação aberta aceita jogos e pagamento**, e não deixa pagar uma locação vazia. Paga, ela só pode ser devolvida. Devolvida ou cancelada, não aceita mais nada. Se alguém tentar, o estado lança um erro de negócio."

Volte em `_incluir_item`:

> "Aqui está outra regra: **o mesmo jogo na mesma plataforma não entra duas vezes** na locação. Para mais cópias, usa a quantidade."

## 3. O preço (1 minuto)

**Mostrar:** `core/dominio/preco.py` e, se der tempo, `retirar_do_estoque` em `core/dominio/jogo.py`.

> "O preço de cada item é **preço diário da plataforma vezes dias vezes quantidade**. O mesmo jogo pode custar R$ 5 no PS3 e R$ 8 no PS4. Quando são **7 dias ou mais, entra 10% de desconto**.
>
> Cada regra de preço é uma classe com o método `calcular`: `PrecoPadrao` e `PrecoLongoPrazo`. Isso é o **Strategy**. A função `escolher_estrategia` olha os dias e decide qual usar. Se surgir uma promoção, **é só criar uma classe nova**, sem mexer nas outras.
>
> O estoque também é regra do domínio: `retirar_do_estoque` **não deixa alugar mais cópias do que tem**."

## 4. As portas e os serviços (1 minuto e meio)

**Mostrar:** `core/porta/entrada.py`, `core/porta/saida.py` e `core/servico/servico_de_locacao.py`.

Em `entrada.py`:

> "As portas de entrada são **classes abstratas**. A `LocacaoService` tem os três casos de uso do enunciado: **criar locação, adicionar jogo e calcular o custo total**, além de remover jogo, pagar, devolver e cancelar."

Em `saida.py`:

> "As portas de saída dizem o que o core precisa do mundo de fora: **salvar uma locação, cobrar um pagamento, mandar um e-mail**. Só a assinatura, nenhuma implementação. As de salvar e buscar são os repositórios: esse é o padrão **Repository**."

Em `servico_de_locacao.py`, mostre o construtor e `adicionar_jogo_a_locacao`:

> "O `ServicoDeLocacao` implementa a porta de entrada. Olhem o construtor: **ele recebe só portas de saída**. Ele não sabe se o repositório é SQLite ou uma lista em memória.
>
> Para adicionar um jogo, ele busca a locação e o jogo, **pede à locação para adicionar** (o State recusa se ela não estiver aberta), tira do estoque e salva. **Tudo pelas portas.**"

**Passagem para a pessoa 2:**

> "Até aqui foi o que está dentro do hexágono. Agora o [nome] mostra o que está em volta e o sistema funcionando."

---

# Pessoa 2: em volta do hexágono e a demonstração (5 minutos)

## 5. Os adaptadores e a ligação (1 minuto)

**Mostrar:** `adaptador/entrada/web/locacao_controller.py`, depois `config/container.py`.

No controller, mostre a rota `adicionar_jogo`:

> "Do lado de fora ficam os adaptadores. O controller é fino: **recebe o JSON, chama a porta e devolve a resposta**. Não tem regra nenhuma aqui. Do outro lado ficam os repositórios com SQLAlchemy, o pagamento e o e-mail simulados."

No `container.py`:

> "E aqui é **o único lugar que sabe quem implementa o quê**. Para trocar o SQLite por Postgres ou o pagamento fake por um real, **mudaria só este arquivo**.
>
> Aqui também aparece o **Observer**: o `NotificadorDeDisponibilidade` recebe dois observadores, um que avisa quem reservou o jogo e outro que escreve no log."

## 6. O caminho de um clique (1 minuto)

**Mostrar:** o diagrama `4-Fluxo-adicionar-jogo` no Structurizr (ou a imagem em `docs/arquitetura/imagens/`).

> "Para juntar tudo, este é o caminho de um clique em 'adicionar jogo'. Os números no diagrama são a ordem.
>
> A tela manda o pedido para o **controller**. O controller chama a porta **`LocacaoService`**. Quem atende é o **`ServicoDeLocacao`**, que pede ao **domínio** para aplicar as regras: a locação está aberta? Tem estoque? Qual o preço?
>
> Para salvar, o serviço chama a porta **`RepositorioDeLocacao`**, e quem grava no banco é o **adaptador SQL**. **O serviço nunca sabe que existe um banco.**"

## 7. Demonstração (2 minutos e meio)

**Mostrar:** o frontend. Diga o padrão enquanto clica.

1. **Nova locação** para a Maria Silva. "A data entrou sozinha."
2. Adicione **Forza Horizon 5 no Xbox por 2 dias**. "R$ 7,50 por dia no Xbox. No PC o mesmo jogo custa R$ 6,00: o preço é da plataforma."
3. Adicione **Minecraft no PC por 7 dias**. "Apareceu o desconto de 10%: é o **Strategy**."
4. Clique em **Remover** no Minecraft. "O jogo sai e o estoque volta."
5. **Receber pagamento**. "A locação passou para paga e os botões mudaram, não dá mais para remover nem adicionar: é o **State**." Mostre a linha `[EMAIL]` no terminal: "o e-mail de confirmação saiu pela porta de notificação."
6. **Catálogo**: Elden Ring está esgotado. **Reserve** para o João e clique em **Repor 1**. Mostre o terminal: "o João foi avisado e o log registrou a volta ao estoque. É o **Observer**."

## 8. Testes e fechamento (30 segundos)

**Mostrar:** o topo de `tests/test_servico_de_locacao.py`.

> "Nos testes, o mesmo `ServicoDeLocacao` recebe **repositórios em memória no lugar do banco**, e funciona sem mudar nada. São 26 testes.
>
> Resumindo: **as regras ficam no core, as tecnologias ficam nos adaptadores, e o `container.py` liga os dois.**"

---

## Se perguntarem

Quem souber responde. Pela divisão, regras e padrões ficam com a pessoa 1; banco, adaptadores e testes com a pessoa 2.

**Onde ficam as regras de negócio?** Em `core/dominio/` (estados, preço, estoque, itens) e em `core/servico/` (a ordem dos passos de cada caso de uso). Controllers e repositórios não decidem nada.

**Como trocar o banco?** Criar classes que implementem as portas de repositório e trocar no `config/container.py`. Os testes já fazem isso com listas em memória.

**Por que só quatro padrões, se o PDF sugere mais?** O PDF lista candidatos e diz que a escolha depende dos requisitos. Usamos os que resolvem um problema real aqui: salvar sem o core conhecer o banco (Repository), as fases da locação (State), as regras de preço (Strategy) e o aviso de jogo disponível (Observer).

**Por que existem `Reserva` e `Avaliacao` se não estão no diagrama do enunciado?** Vêm da Etapa 02 (reservas e avaliações), que o diagrama não cobre. Têm regras próprias, por isso ficaram no domínio.

**O que acontece se o pagamento for recusado?** O serviço lança erro antes de salvar, a transação é desfeita e a locação continua aberta.

Para qualquer detalhe a mais, o `RESUMO.md` tem cada arquivo, cada regra e o porquê de cada padrão.
