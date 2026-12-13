# Roteiro da apresentação (cerca de 8 minutos)

Este é o texto da fala, parte por parte. Não precisa ler palavra por palavra: as frases em negrito são as que importam, o resto você conta do seu jeito.

O sistema usa quatro padrões: **Repository, State, Strategy e Observer**. É só isso que precisa lembrar.

## Antes de começar

Deixe aberto:

1. O hexágono: `docs/arquitetura/hexagono.svg` no navegador.
2. O editor com a pasta `locadora/` aberta.
3. A API rodando num terminal visível (`uv run python -m locadora`). É ali que aparecem os e-mails.
4. O frontend: `http://localhost:5173`.
5. Os diagramas C4: `http://localhost:8081/workspace/1/diagrams`.

Reinicie a API logo antes, para começar com os dados de exemplo limpos.

## 1. Como o código está organizado (1 minuto)

**Mostrar:** o hexágono e, ao lado, a árvore de pastas do editor.

> "Vou mostrar como o código ficou organizado. O desenho e as pastas têm a mesma forma.
>
> A pasta **`core`** é o centro do hexágono. Dentro dela ficam **`dominio`**, com as entidades e as regras; **`porta`**, com as interfaces; e **`servico`**, com os casos de uso.
>
> A pasta **`adaptador`** é o anel de fora. Ela se divide em **`entrada`**, que é quem chama o sistema (a API REST e um agendador), e **`saida`**, que é quem o sistema chama (banco, e-mail, pagamento, redes sociais).
>
> E a pasta **`config`** tem um arquivo só que importa: o `container.py`, que liga uma coisa na outra. Já mostro ele.
>
> A regra que segui: **nada dentro de `core` importa FastAPI, SQLAlchemy ou qualquer biblioteca de fora.** O core é Python puro."

## 2. O domínio: onde estão as regras (2 minutos)

**Mostrar:** `core/dominio/locacao.py`, depois `core/dominio/preco.py`.

Em `locacao.py`, mostre os métodos `adicionar_jogo`, `pagar`, `devolver` e `cancelar`:

> "Esta é a `Locacao`. Repare que ela **não tem nenhum `if status == ...`**. Cada operação é repassada para um objeto de estado. Isso é o padrão **State**."

Desça até as classes `EstadoAberta`, `EstadoPaga`, `EstadoDevolvida` e `EstadoCancelada`:

> "São quatro estados. **Só a locação aberta aceita jogos e pagamento**, e não deixa pagar uma locação vazia. Paga, ela só pode ser devolvida. Devolvida ou cancelada, não aceita mais nada. Se alguém tentar, o estado lança um erro de negócio."

Volte em `_incluir_item`:

> "Aqui está outra regra: **o mesmo jogo na mesma plataforma não entra duas vezes** na locação. Para mais cópias, usa a quantidade."

Abra `preco.py`:

> "O preço de cada item é **preço diário da plataforma vezes dias vezes quantidade**. Quando são **7 dias ou mais, entra 10% de desconto**.
>
> Cada regra de preço é uma classe com o método `calcular`: `PrecoPadrao` e `PrecoLongoPrazo`. Isso é o **Strategy**. A função `escolher_estrategia` olha os dias e decide qual usar.
>
> Se amanhã surgir uma promoção de fim de semana, **é só criar uma classe nova**, sem mexer nas outras."

Se der tempo, cite em uma frase: "O estoque também é regra do domínio: em `jogo.py`, `retirar_do_estoque` não deixa alugar mais cópias do que tem."

## 3. As portas e os serviços (1 minuto e meio)

**Mostrar:** `core/porta/entrada.py`, `core/porta/saida.py` e `core/servico/servico_de_locacao.py`.

Em `entrada.py`:

> "As portas de entrada são **classes abstratas**. A `LocacaoService` tem os três casos de uso do enunciado: **criar locação, adicionar jogo e calcular o custo total**, além de remover jogo, pagar, devolver e cancelar."

Em `saida.py`:

> "As portas de saída dizem o que o core precisa do mundo de fora: **salvar uma locação, cobrar um pagamento, mandar um e-mail**. Só a assinatura, nenhuma implementação. As de salvar e buscar são os repositórios: esse é o padrão **Repository**."

Em `servico_de_locacao.py`, mostre o construtor:

> "O `ServicoDeLocacao` implementa a porta de entrada. Olhem o construtor: **ele recebe só portas de saída**. Ele não sabe se o repositório é SQLite ou uma lista em memória."

Mostre `adicionar_jogo_a_locacao` e `pagar_locacao`:

> "Para adicionar um jogo, o serviço busca a locação e o jogo, **pede à locação para adicionar** (e o State recusa se ela não estiver aberta), tira do estoque e salva.
>
> Para pagar, primeiro o State valida se pode, depois o serviço chama o gateway de pagamento, salva e manda o e-mail de confirmação. **Tudo pelas portas.**"

## 4. Os adaptadores e a ligação (1 minuto)

**Mostrar:** `adaptador/entrada/web/locacao_controller.py`, depois `config/container.py`.

No controller, mostre a rota `adicionar_jogo`:

> "O controller é fino: **recebe o JSON, chama a porta e devolve a resposta**. Não tem regra nenhuma aqui. O `@banco.transacional` abre e fecha a transação em volta de cada requisição."

Abra a pasta `adaptador/saida/` e cite os nomes:

> "Do outro lado ficam as implementações das portas de saída: os repositórios com SQLAlchemy, o gateway de pagamento e o e-mail simulados e o bcrypt para senha."

No `container.py`:

> "E aqui é **o único lugar que sabe quem implementa o quê**. Se eu quisesse trocar o SQLite por Postgres ou o pagamento fake por um real, **mudaria só este arquivo**.
>
> Aqui também aparece o **Observer**: o `NotificadorDeDisponibilidade` recebe dois observadores, um que avisa quem reservou o jogo e outro que escreve no log."

## 5. Demonstração (2 minutos)

**Mostrar:** o frontend. Diga o padrão enquanto clica.

1. **Nova locação** para a Maria Silva. "A data entrou sozinha."
2. Adicione **Forza Horizon 5 no Xbox por 2 dias**. "R$ 7,50 por dia no Xbox. No PC o mesmo jogo custa R$ 6,00: o preço é da plataforma."
3. Adicione **Minecraft no PC por 7 dias**. "Apareceu o desconto de 10%: é o **Strategy** que vimos no código."
4. Clique em **Remover** no Minecraft. "O jogo sai e o estoque volta."
5. **Receber pagamento**. "A locação passou para paga e os botões mudaram, não dá mais para remover nem adicionar: é o **State**." Mostre a linha `[EMAIL]` no terminal: "o e-mail de confirmação saiu pela porta de notificação."
6. **Catálogo**: Elden Ring está esgotado. **Reserve** para o João e clique em **Repor 1**. Mostre o terminal: "o João foi avisado e o log registrou a volta ao estoque. É o **Observer**."

## 6. Testes e fechamento (30 segundos)

**Mostrar:** o topo de `tests/test_servico_de_locacao.py`.

> "Nos testes, o mesmo `ServicoDeLocacao` recebe **repositórios em memória no lugar do banco**, e funciona sem mudar nada. São 26 testes, cobrindo preço, estados, casos de uso e a API.
>
> Resumindo: **as regras ficam no core, as tecnologias ficam nos adaptadores, e o `container.py` liga os dois.**"

## Se perguntarem

**Onde ficam as regras de negócio?** Em `core/dominio/` (estados, preço, estoque, itens) e em `core/servico/` (a ordem dos passos de cada caso de uso). Controllers e repositórios não decidem nada.

**Como trocar o banco?** Criar classes que implementem as portas de repositório e trocar no `config/container.py`. Os testes já fazem isso com listas em memória.

**Por que só quatro padrões, se o PDF sugere mais?** O PDF lista candidatos e diz que a escolha depende dos requisitos. Usei os que resolvem um problema real aqui: salvar sem o core conhecer o banco (Repository), as fases da locação (State), as regras de preço (Strategy) e o aviso de jogo disponível (Observer).

**Por que existem `Reserva` e `Avaliacao` se não estão no diagrama do enunciado?** Vêm da Etapa 02 (reservas e avaliações), que o diagrama não cobre. Têm regras próprias, por isso ficaram no domínio.

**O que acontece se o pagamento for recusado?** O serviço lança erro antes de salvar, a transação é desfeita e a locação continua aberta.

Para qualquer detalhe a mais, o `RESUMO.md` tem cada arquivo, cada regra e o porquê de cada padrão.
