# Locadora de jogos: arquitetura hexagonal e padrões de projeto

Este documento explica como o sistema está organizado: as partes da arquitetura, o papel de cada arquivo, onde estão as regras de negócio e por que cada padrão de projeto foi usado. Como rodar o projeto está no `README.md`, e o roteiro da apresentação no `ROTEIRO.md`.

## 1. A arquitetura

![Arquitetura hexagonal da locadora](docs/arquitetura/hexagono.svg)

No centro está o core. Na borda ficam as portas (em amarelo). No anel ficam os adaptadores: à esquerda os de entrada (quem chama o sistema), à direita os de saída (o que o sistema usa). Do lado de fora estão as pessoas e os sistemas externos.

A regra mais importante: **a dependência sempre aponta para dentro**. Os adaptadores importam o core. O core nunca importa um adaptador. Dá para conferir no código: nenhum arquivo dentro de `locadora/core/` importa FastAPI, SQLAlchemy ou qualquer coisa de fora.

### As partes

**Domínio (`core/dominio/`).** Cada classe do diagrama do enunciado virou uma classe Python: `Jogo`, `Plataforma`, `JogoPlataforma`, `Cliente`, `Locacao`, `ItemLocacao`, `Console`, `Acessorio` e `UtilizacaoDoConsolePeloCliente`. As regras que pertencem a um objeto ficaram dentro dele. Por exemplo, quem sabe calcular o custo de um item é o próprio `ItemLocacao`, e quem sabe se aceita um jogo novo é a própria `Locacao`.

Além das nove classes do diagrama, o domínio tem duas entidades que vieram da Etapa 02, que o diagrama não cobre:

- **`Reserva`** (`reserva.py`), para o item I (fazer reservas) e o item IV (avisar quando um jogo volta a ficar disponível). Guarda quem reservou, o jogo em qual plataforma, a data e se o cliente já foi avisado. Aponta para `JogoPlataforma`, e não para `Jogo`, porque o estoque é por plataforma: um jogo pode estar esgotado no PC e disponível no PS4.
- **`Avaliacao`** (`avaliacao.py`), para o item II (avaliações e comentários). Guarda cliente, jogo, nota, comentário e data. Não cabia em `Jogo` nem em `Locacao`: um jogo recebe várias avaliações de clientes diferentes, e a avaliação é sobre o jogo, não sobre uma locação.

As duas ficaram no domínio porque têm regras próprias: a nota vai de 1 a 5, o comentário tem até 500 caracteres, só avalia quem pagou uma locação com o jogo, e só se reserva jogo esgotado. As demais classes da pasta (estados da locação, estratégias de preço, `ContaDoCliente`, exceções) não são entidades novas: são as peças dos padrões de projeto e o apoio ao domínio.

**Portas de entrada (`core/porta/entrada.py`).** O que o sistema oferece, escrito como interfaces. A principal é a `LocacaoService`, com `criar_locacao`, `adicionar_jogo_a_locacao` e `calcular_custo_total`, os três casos de uso do enunciado. Quem chama o sistema (API, agendador, testes) só conhece essas interfaces.

**Portas de saída (`core/porta/saida.py`).** O que o core precisa do mundo de fora: `RepositorioDeLocacao`, `RepositorioDeJogo`, `GatewayDePagamento`, `ServicoDeNotificacao` e outras. O core diz "salve esta locação" e não sabe se vai para SQLite, Postgres ou uma lista em memória.

**Serviços de aplicação (`core/servico/`).** O `ServicoDeLocacao` implementa a porta `LocacaoService`. Ele coordena o caso de uso: busca o que precisa pelas portas de saída, pede ao domínio que aplique as regras e salva o resultado. Não tem regra de negócio "solta", só a orquestração.

**Adaptadores (`adaptador/`).** Controllers REST, agendador, repositórios SQL, e-mail e pagamento simulados, compartilhamento em redes sociais e criptografia. São a parte trocável.

**Composição (`config/container.py`).** Alguém precisa decidir que o `RepositorioDeLocacao` usado será o de SQL. Essa decisão fica num único arquivo, que cria os adaptadores e os entrega aos serviços. É o único lugar que conhece os dois lados.

### Os diagramas C4

A arquitetura está documentada no modelo C4 em `docs/arquitetura/`. O arquivo fonte é o `workspace.dsl`, e as imagens prontas estão em `docs/arquitetura/imagens/`:

| Diagrama | O que mostra |
|---|---|
| `1-Contexto.png` (nível 1) | Quem usa o sistema (atendente e cliente) e com quais sistemas externos ele conversa |
| `2-Containers.png` (nível 2) | As partes que rodam separadas: aplicação web, API e banco de dados |
| `3-Componentes-API.png` (nível 3) | A API por dentro: o hexágono com adaptadores de entrada, portas, serviços, domínio e adaptadores de saída |
| `4-Fluxo-adicionar-jogo.png` | O caminho de uma chamada "adicionar jogo", passo a passo |
| `5-Fluxo-pagamento.png` | O pagamento e o e-mail de confirmação |
| `6-Implantacao-local.png` | Como tudo roda na máquina durante a apresentação |

No diagrama de componentes, as setas seguem o caminho da chamada para facilitar a leitura da esquerda para a direita. No código, a dependência é sempre para dentro.

## 2. Os arquivos, um por um

### Core: regras de negócio, sem nenhuma tecnologia

| Arquivo | O que tem |
|---|---|
| `core/dominio/jogo.py` | `Plataforma`, `JogoPlataforma` (preço e estoque por plataforma) e `Jogo` |
| `core/dominio/cliente.py` | `Cliente` e suas validações |
| `core/dominio/locacao.py` | `Locacao`, `ItemLocacao`, `StatusLocacao` e os estados `EstadoAberta`, `EstadoPaga`, `EstadoDevolvida`, `EstadoCancelada` (State) |
| `core/dominio/preco.py` | Estratégias de preço (Strategy): `PrecoPadrao` e `PrecoLongoPrazo`, e a função `escolher_estrategia`, que decide pelos dias |
| `core/dominio/console.py` | `Console`, `Acessorio`, os acessórios extras com seus preços (`TipoAcessorioExtra`) e `UtilizacaoDoConsolePeloCliente` |
| `core/dominio/conta.py` | `ContaDoCliente`: soma as locações e os usos de console do cliente |
| `core/dominio/reserva.py` | `Reserva` de jogo esgotado |
| `core/dominio/avaliacao.py` | `Avaliacao` (nota e comentário) |
| `core/dominio/excecoes.py` | `ErroDeNegocio` e `RecursoNaoEncontrado`. O core lança só um código de mensagem, e a tradução fica no adaptador |
| `core/porta/entrada.py` | Portas de entrada: `LocacaoService`, `JogoService`, `ClienteService`, `ConsoleService`, `AvaliacaoService`, `ReservaService` |
| `core/porta/saida.py` | Portas de saída: os repositórios, `GatewayDePagamento`, `ServicoDeNotificacao`, `CompartilhadorRedeSocial`, `CriptografiaDeSenha` |
| `core/servico/servico_de_locacao.py` | O `ServicoDeLocacao` pedido no enunciado: criar locação, adicionar e remover jogo, calcular custo, pagar, devolver, cancelar, compartilhar e lembretes |
| `core/servico/servico_de_jogo.py` | Plataformas, cadastro de jogos, disponibilidade e reposição de estoque |
| `core/servico/servico_de_cliente.py` | Cadastro de cliente e conta do cliente |
| `core/servico/servico_de_console.py` | Cadastro de console e registro de uso |
| `core/servico/servico_de_avaliacao.py` | Avaliações e média |
| `core/servico/servico_de_reserva.py` | Reservas |
| `core/servico/controle_de_estoque.py` | Devolve jogos ao estoque e avisa os observadores quando um jogo esgotado volta |
| `core/servico/buscas.py` | Buscas por id que lançam "não encontrado", usadas por vários serviços |
| `core/observer.py` | Padrão Observer: `NotificadorDeDisponibilidade` e `AvisoDeReservaObserver` |

### Adaptadores de entrada: quem chama o core

| Arquivo | O que faz |
|---|---|
| `adaptador/entrada/web/locacao_controller.py` | O `LocacaoController` do enunciado, com `/locacoes` e `/locacoes/{id}/jogos`. Recebe o HTTP, chama a `LocacaoService` e devolve JSON |
| `adaptador/entrada/web/jogo_controller.py`, `plataforma_controller.py`, `cliente_controller.py`, `console_controller.py`, `reserva_controller.py` | Os demais endpoints, um arquivo por recurso |
| `adaptador/entrada/web/dto.py` | O formato do JSON que entra e sai. Fica fora do core para o domínio não depender do formato HTTP |
| `adaptador/entrada/web/tratador_de_erros.py` | Transforma erros do core em respostas HTTP: 404 (não encontrado), 422 (regra de negócio), 400 (dados inválidos) |
| `adaptador/entrada/web/mensagens.py` e `i18n/*.json` | Traduz os códigos de erro do core para português, inglês ou espanhol |
| `adaptador/entrada/agendador/lembrete_de_devolucao.py` | Chama o caso de uso de lembretes todo dia às 9h. Mostra que o mesmo core pode ser acionado pelo relógio, e não só por HTTP |

### Adaptadores de saída: o que o core usa

| Arquivo | O que faz |
|---|---|
| `adaptador/saida/persistencia/repositorios.py` | Implementa cada porta `Repositorio*` gravando e lendo do banco |
| `adaptador/saida/persistencia/entidades.py` | As tabelas do banco. São separadas das classes do domínio para o domínio não ter nada de banco |
| `adaptador/saida/persistencia/mapeador.py` | Converte as linhas do banco em objetos do domínio |
| `adaptador/saida/persistencia/banco.py` | Conexão e transação: cada requisição roda inteira numa transação, e se der erro tudo é desfeito |
| `adaptador/saida/pagamento/gateway_fake.py` | Implementa `GatewayDePagamento` de forma simulada |
| `adaptador/saida/notificacao/email_fake.py` | Implementa `ServicoDeNotificacao` escrevendo o e-mail no log |
| `adaptador/saida/redesocial/compartilhador_por_link.py` | Implementa `CompartilhadorRedeSocial` gerando links do Facebook, X e WhatsApp |
| `adaptador/saida/seguranca/criptografia_bcrypt.py` | Implementa `CriptografiaDeSenha`: guarda só o hash da senha |
| `adaptador/saida/log/log_de_disponibilidade.py` | Segundo observador do Observer: registra no log quando um jogo volta ao estoque |

### Configuração, testes e frontend

| Arquivo ou pasta | O que tem |
|---|---|
| `config/container.py` | Liga cada porta ao seu adaptador. É o único lugar que conhece core e adaptadores ao mesmo tempo |
| `config/dados_iniciais.py` | Cadastra plataformas, jogos, clientes e consoles de exemplo, usando as próprias portas de entrada |
| `config/configuracoes.py` | Endereço do banco e horário dos lembretes |
| `main.py` | Monta a aplicação: cria o container e registra os controllers |
| `tests/fakes.py` | Outra implementação das portas de saída, em memória. É a prova de que o core não depende do banco |
| `tests/test_*.py` | Testes das regras do domínio, dos casos de uso (sem banco) e da API completa |
| `frontend/` | A tela do balcão. É um cliente da API REST, que fica fora do hexágono |
| `docs/arquitetura/` | Diagramas C4 |

## 3. As regras de negócio: quais são e onde estão

Todas as regras estão no core. Os adaptadores não decidem nada: só traduzem e repassam.

### Jogos e plataformas

| Regra | Onde |
|---|---|
| Um jogo roda em uma ou mais plataformas, e cadastrar um jogo sem plataforma é proibido | `ServicoDeJogo.cadastrar_jogo` |
| O preço diário é por plataforma: o mesmo jogo pode custar R$ 5,00 no PS3 e R$ 8,00 no PS4. Por isso o preço fica em `JogoPlataforma`, e não em `Jogo` | `JogoPlataforma` em `jogo.py` |
| O mesmo jogo não pode ser cadastrado duas vezes na mesma plataforma | `Jogo.adicionar_plataforma` |
| A plataforma precisa existir (estar cadastrada) | `Jogo.adicionar_plataforma` e `ServicoDeJogo.cadastrar_jogo` |
| Preço diário maior que zero e estoque nunca negativo | `JogoPlataforma.__init__` |
| Título obrigatório | `Jogo.renomear` |

### Clientes

| Regra | Onde |
|---|---|
| Nome obrigatório, e-mail com "@" (guardado em minúsculas) e senha obrigatória | `Cliente.__init__` |
| Senha com pelo menos 6 caracteres | `ServicoDeCliente.cadastrar_cliente` |
| A senha nunca é guardada pura, só o hash | `ServicoDeCliente` usa a porta `CriptografiaDeSenha` |
| Não podem existir dois clientes com o mesmo e-mail | `ServicoDeCliente.cadastrar_cliente` |

### Locação

| Regra | Onde |
|---|---|
| Toda locação nasce ABERTA, com a data de hoje registrada automaticamente | `Locacao.nova` |
| A locação precisa de um cliente | `Locacao.__init__` |
| Cada item tem seus próprios dias e quantidade (o exemplo do enunciado: X no Xbox por 2 dias e Y no PC por 5 dias) | `ItemLocacao` |
| Dias e quantidade são pelo menos 1 | `ItemLocacao.__init__` |
| O preço diário é copiado para o item na hora da locação. Se o preço do jogo mudar depois, a locação antiga não muda | `ItemLocacao.novo` |
| O mesmo jogo na mesma plataforma não entra duas vezes na mesma locação | `Locacao._incluir_item` |
| A data de devolução de cada item é a data da locação mais os dias | `ItemLocacao.calcular_data_de_devolucao` |

### Preço e custo

| Regra | Onde |
|---|---|
| Custo do item = preço diário x dias x quantidade | `PrecoPadrao.calcular` |
| Com 7 dias ou mais, o item tem 10% de desconto | `escolher_estrategia` (escolhe) e `PrecoLongoPrazo` (aplica) |
| Valores sempre arredondados para 2 casas, com `Decimal` (nunca `float`, para não ter erro de centavos) | `arredondar` em `preco.py` |
| Custo total da locação = soma dos itens | `Locacao.calcular_custo` |

Exemplo do enunciado, testado em `test_servico_de_locacao.py`: jogo X no Xbox (R$ 5,00) por 2 dias mais jogo Y no PC (R$ 4,00) por 5 dias dá R$ 10,00 + R$ 20,00 = R$ 30,00.

### Estoque

| Regra | Onde |
|---|---|
| Adicionar um jogo à locação retira as unidades do estoque daquela plataforma | `ServicoDeLocacao.adicionar_jogo_a_locacao` |
| Não dá para alugar mais unidades do que há em estoque | `JogoPlataforma.retirar_do_estoque` |
| Remover o jogo, devolver ou cancelar a locação põe as unidades de volta | `ControleDeEstoque.devolver` |

### Andamento da locação (estados)

| Regra | Onde |
|---|---|
| Só uma locação ABERTA aceita adicionar ou remover jogos, ser paga ou ser cancelada | `EstadoAberta` |
| Não dá para pagar uma locação sem jogos | `EstadoAberta.pagar` |
| Só uma locação PAGA pode ser devolvida | `EstadoPaga.devolver` |
| DEVOLVIDA e CANCELADA são estados finais: nenhuma operação é permitida | `EstadoDevolvida`, `EstadoCancelada` |

### Pagamento

| Regra | Onde |
|---|---|
| Antes de cobrar, o sistema confere se a locação pode ser paga | `ServicoDeLocacao.pagar_locacao` chama `locacao.pagar()` antes do gateway |
| Se o pagamento for recusado, a locação continua ABERTA | `ServicoDeLocacao.pagar_locacao` |
| Depois de pagar, o cliente recebe um e-mail de confirmação | `ServicoDeLocacao.pagar_locacao`, pela porta `ServicoDeNotificacao` |

### Etapa 02: reservas, avaliações, redes sociais e lembretes

| Regra | Onde |
|---|---|
| Só dá para reservar um jogo esgotado naquela plataforma | `ServicoDeReserva.reservar` |
| Quando o jogo esgotado volta ao estoque, quem reservou recebe um e-mail e a reserva vira NOTIFICADA | `ControleDeEstoque` e `AvisoDeReservaObserver` |
| Só avalia um jogo quem tem uma locação paga (ou já devolvida) com ele | `ServicoDeAvaliacao._cliente_ja_locou_jogo` |
| Uma avaliação por cliente por jogo, nota de 1 a 5 e comentário de até 500 caracteres | `ServicoDeAvaliacao` e `Avaliacao` |
| A média das notas tem uma casa decimal | `ServicoDeAvaliacao.calcular_media` |
| Só se compartilha uma locação paga ou devolvida | `ServicoDeLocacao.compartilhar_locacao` |
| Lembrete de devolução vai para itens de locações pagas que vencem até amanhã (ou já venceram) | `ServicoDeLocacao.enviar_lembretes_de_devolucao` |

### Consoles

| Regra | Onde |
|---|---|
| Console precisa de nome e de preço por hora maior que zero | `Console.__init__` |
| O uso precisa terminar depois de começar | `UtilizacaoDoConsolePeloCliente.__init__` |
| Hora ou fração é cobrada como hora cheia: 1h20 vira 2 horas | `UtilizacaoDoConsolePeloCliente.calcular_horas_cobradas` |
| Acessórios extras somam ao preço por hora: headphone R$ 2,00, controle extra R$ 3,00, Kinect R$ 5,00 | `TipoAcessorioExtra` e `UtilizacaoDoConsolePeloCliente.preco_por_hora` |
| A conta do cliente soma as locações (menos as canceladas) e os usos de console | `ServicoDeCliente.consultar_conta` e `ContaDoCliente` |

## 4. Os padrões de projeto: onde e por quê

O PDF sugere vários padrões. Foram usados quatro, cada um resolvendo um problema concreto desta locadora.

### Repository

**Onde:** as interfaces `Repositorio*` em `core/porta/saida.py` e as implementações em `adaptador/saida/persistencia/repositorios.py`.

**Por quê:** o core precisa salvar e buscar locações, jogos e clientes, mas não pode saber como. O repositório se comporta como uma "coleção" de objetos do domínio: `salvar(locacao)`, `buscar_por_id(id)`. Atrás dele pode estar SQLite, Postgres ou uma lista em memória. Os testes usam a lista em memória (`tests/fakes.py`) e a aplicação usa o banco, com o mesmo core.

### State

**Onde:** `EstadoLocacao` e os estados `EstadoAberta`, `EstadoPaga`, `EstadoDevolvida` e `EstadoCancelada` em `core/dominio/locacao.py`.

**Por quê:** a locação se comporta de um jeito diferente em cada fase. Aberta aceita jogos, paga só pode ser devolvida, cancelada não aceita nada. Sem State, cada método da `Locacao` teria um `if status == ...`, e uma regra esquecida em um método vira um bug. Com State, cada estado é uma classe que libera só o que pode fazer, e o resto lança erro por padrão. A `Locacao` só repassa a chamada ao estado atual.

### Strategy

**Onde:** `EstrategiaDePreco`, `PrecoPadrao` e `PrecoLongoPrazo` em `core/dominio/preco.py`.

**Por quê:** a locadora tem mais de uma política de preço (normal e com desconto para locações longas), e o enunciado fala em promoções. Sem Strategy, o cálculo viraria uma sequência de `if dias >= 7 ... elif promoção ... else`, que cresce a cada regra nova. Com Strategy, cada política é uma classe com o método `calcular`. Uma promoção nova é uma classe nova, sem mexer nas que já existem.

### Observer

**Onde:** `NotificadorDeDisponibilidade` (o subject) e `AvisoDeReservaObserver` em `core/observer.py`, mais o `LogDeDisponibilidadeObserver` em `adaptador/saida/log/`.

**Por quê:** quando um jogo esgotado volta ao estoque, várias coisas precisam acontecer: avisar quem reservou e registrar no log, e no futuro talvez mais. Se o `ControleDeEstoque` chamasse cada uma diretamente, ele teria de mudar a cada novidade. Com Observer, o controle só avisa "voltou ao estoque", e cada interessado se registra e reage do seu jeito.

## 5. O caminho de uma requisição: adicionar um jogo à locação

Este é o fluxo do diagrama `4-Fluxo-adicionar-jogo.png`, seguindo os arquivos:

1. O atendente escolhe Minecraft no PC por 7 dias. O navegador envia `POST /locacoes/3/jogos` com `{ "jogoId": 3, "plataformaId": 4, "dias": 7 }`.
2. **Adaptador de entrada.** Em `locacao_controller.py`, o JSON é validado pelo DTO `AdicionarJogoRequest`, a transação é aberta (`@banco.transacional`) e o controller chama a porta `locacao_service.adicionar_jogo_a_locacao(...)`.
3. **Serviço de aplicação.** O `ServicoDeLocacao` busca a locação e o jogo pelas portas de saída.
4. **Domínio.** O serviço chama `locacao.adicionar_jogo(...)`, que repassa ao estado atual (State). Se a locação estiver paga, o próprio estado recusa. Também chama `retirar_do_estoque(...)`, que recusa se não houver unidades.
5. **Preço.** O `ItemLocacao` usa `escolher_estrategia` para pegar a estratégia certa. Com 7 dias, vem a `PrecoLongoPrazo` (Strategy), que aplica 10%.
6. **Adaptador de saída.** O serviço chama `repositorio.salvar(...)`. Quem atende é o `RepositorioDeLocacaoSql`, que grava no banco usando o mapeador.
7. A transação é confirmada e o controller transforma a locação em JSON (`LocacaoResponse`).

Se algo falhar no passo 4 (estoque, estado), o core lança `ErroDeNegocio`, a transação é desfeita e o `tratador_de_erros.py` responde 422 com a mensagem traduzida.

## 6. Os testes como prova da arquitetura

São 26 testes. Os mais importantes para a apresentação:

- `test_servico_de_locacao.py` roda os casos de uso **sem banco e sem API**, usando os repositórios em memória de `tests/fakes.py`. É a prova de que o core é independente: o mesmo `ServicoDeLocacao` funciona com outro adaptador.
- `test_preco.py`, `test_estado_da_locacao.py` e `test_console_e_conta.py` testam as regras do domínio isoladamente, sem banco e sem API.
- `test_locacao_api.py` testa o caminho completo, do HTTP até o banco.

## 7. Perguntas que o professor pode fazer

**Por que o core não usa nada do framework web?** Para não depender dele. Se trocarmos a API REST por uma linha de comando, ou o framework por outro, o core continua igual. Hoje o core já é chamado de três jeitos diferentes: pelos controllers REST, pelo agendador e pelos testes.

**Como trocar o banco de dados?** Para outro banco relacional, basta mudar o endereço de conexão. Para um banco diferente (MongoDB, por exemplo), basta criar classes que implementem as portas `Repositorio*` e trocá-las no `container.py`. O core não muda. Os testes já fazem exatamente isso com repositórios em memória.

**Onde fica a transação, e por que não no core?** Fica no adaptador de entrada (`@banco.transacional` em cada endpoint). Transação é detalhe de banco de dados, e o core não sabe que existe um banco.

**Por que as tabelas são separadas das classes do domínio?** Para o domínio não ter nenhuma marca de banco. O `mapeador.py` faz a conversão. Se a estrutura das tabelas mudar, só o adaptador muda.

**Por que só quatro padrões, se o PDF sugere mais?** O PDF lista candidatos e diz que a escolha depende dos requisitos. Ficaram os que resolvem um problema real aqui: salvar sem o core conhecer o banco (Repository), as fases da locação (State), as regras de preço (Strategy) e o aviso de jogo disponível (Observer).

**Python não tem interface. Como as portas funcionam?** Com classes abstratas (`ABC` e `@abstractmethod`). Se um adaptador herda de `RepositorioDeLocacao` e esquece algum método, o Python dá erro ao tentar criar o objeto.

**Se a regra de desconto mudar para 5 dias, o que muda?** Uma linha: `DIAS_PARA_LONGO_PRAZO` em `core/dominio/preco.py`. A API, o banco e o frontend não mudam.

## 8. Limitações conhecidas

- Pagamento e e-mail são simulados. O e-mail de confirmação é enviado na mesma requisição do pagamento. Para usar serviços reais, basta criar outros adaptadores para as mesmas portas.
- Os textos dos e-mails e lembretes estão só em português. A tradução foi feita nas respostas da API.
- Promoções especiais (citadas no item IV da Etapa 02) não foram implementadas, mas o Strategy já deixa o lugar pronto para elas.
