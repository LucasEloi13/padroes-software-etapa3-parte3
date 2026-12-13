/*
 * Arquitetura da Locadora de Jogos no modelo C4 (https://c4model.com).
 *
 * Nível 1: Contexto do sistema
 * Nível 2: Containers
 * Nível 3: Componentes da API (a arquitetura hexagonal)
 * Extras:  dois diagramas dinâmicos (fluxos) e o diagrama de implantação local
 *
 * Para abrir: veja docs/arquitetura/README.md
 */
workspace "Locadora de Jogos" "Sistema de locação de jogos digitais com arquitetura hexagonal (atividade de Padrões de Software, IFMA)." {

    !identifiers hierarchical

    model {
        atendente = person "Atendente da locadora" "Cria locações, adiciona jogos, recebe pagamentos, registra devoluções e reservas no balcão."
        cliente = person "Cliente" "Aluga jogos e usa consoles na loja. Recebe e-mails de confirmação, lembretes e avisos de reserva."

        gatewayPagamento = softwareSystem "Gateway de pagamento" "Processa o pagamento das locações. No protótipo é simulado e só escreve no log." "Externo"
        servicoEmail = softwareSystem "Serviço de e-mail" "Envia e-mails aos clientes. No protótipo é simulado e só escreve no log." "Externo"
        redesSociais = softwareSystem "Redes sociais" "Facebook, X e WhatsApp, onde o cliente compartilha locações e avaliações." "Externo"

        locadora = softwareSystem "Locadora de Jogos" "Gerencia jogos, plataformas, clientes, locações, consoles, reservas e avaliações." {

            web = container "Aplicação web" "Tela do balcão: locações, catálogo, clientes e consoles. Fala com a API por HTTP/JSON." "React 18, Vite" "Navegador"

            api = container "API da locadora" "Regras de negócio e casos de uso, expostos como API REST. Organizada em arquitetura hexagonal." "Python 3.13, FastAPI, SQLAlchemy" {

                group "Adaptadores de entrada" {
                    controllers = component "Controllers REST" "Traduzem HTTP em chamadas às portas de entrada. Validam o JSON (Pydantic), abrem a transação e traduzem erros para pt, en e es." "FastAPI APIRouter" "Adaptador"
                    agendador = component "Agendador de lembretes" "Todo dia às 9h chama o caso de uso de lembretes de devolução. Mesmo core, outro gatilho." "Thread Python" "Adaptador"
                }

                group "Core (hexágono)" {
                    portasEntrada = component "Portas de entrada" "O que o sistema oferece: LocacaoService, JogoService, ClienteService, ConsoleService, AvaliacaoService, ReservaService." "Classes abstratas (ABC)" "Porta"
                    servicos = component "Serviços de aplicação" "Implementam os casos de uso: ServicoDeLocacao (criar, adicionar e remover jogo, calcular custo, pagar, devolver), ServicoDeJogo, ServicoDeCliente, ServicoDeConsole, ServicoDeReserva e ControleDeEstoque." "Python puro" "Core"
                    dominio = component "Modelo de domínio" "Entidades e regras de negócio: Locacao, ItemLocacao, regras de preço, Jogo, Plataforma, Cliente, Console, Reserva, Avaliacao e ContaDoCliente." "Python puro" "Core"
                    portasSaida = component "Portas de saída" "O que o sistema precisa de fora: RepositorioDeLocacao, RepositorioDeJogo e demais repositórios, GatewayDePagamento, ServicoDeNotificacao, CompartilhadorRedeSocial, CriptografiaDeSenha." "Classes abstratas (ABC)" "Porta"
                }

                group "Adaptadores de saída" {
                    repositorios = component "Repositórios SQL" "Implementam as portas Repositorio*. Convertem entidades do banco em objetos do domínio (mapeador)." "SQLAlchemy 2" "Adaptador"
                    pagamento = component "Gateway de pagamento simulado" "Implementa GatewayDePagamento. Aprova pagamentos de valor positivo." "Python" "Adaptador"
                    email = component "E-mail simulado" "Implementa ServicoDeNotificacao. Escreve o e-mail no log." "Python logging" "Adaptador"
                    compartilhador = component "Compartilhador por link" "Implementa CompartilhadorRedeSocial. Gera o link de compartilhamento de cada rede." "urllib" "Adaptador"
                    criptografia = component "Criptografia de senha" "Implementa CriptografiaDeSenha. Guarda só o hash." "bcrypt" "Adaptador"
                }

                composicao = component "Composição (container.py)" "Único lugar que conhece os dois lados: cria os adaptadores e injeta nos serviços do core." "Python" "Configuracao"
            }

            banco = container "Banco de dados" "Jogos, plataformas, clientes, locações e itens, consoles, reservas e avaliações." "SQLite" "Banco"
        }

        # ---------------------------------------------------------------- relacionamentos

        # Contexto
        atendente -> locadora.web "Usa no balcão" "Navegador"
        cliente -> redesSociais "Compartilha locações e avaliações em"
        servicoEmail -> cliente "Envia confirmação de pagamento, lembretes e avisos de reserva para"
        locadora.api -> gatewayPagamento "Cobra as locações usando" "HTTPS"
        locadora.api -> servicoEmail "Envia e-mails usando" "SMTP"
        locadora.api -> redesSociais "Gera links de compartilhamento para" "URL"

        # Containers
        locadora.web -> locadora.api.controllers "Faz chamadas para" "HTTP/JSON (proxy /api)"

        # Componentes: as setas seguem o caminho da chamada (entrada -> core -> saída).
        # No código, a dependência é sempre para dentro: os adaptadores importam as portas,
        # e o core não importa nenhum adaptador.
        locadora.api.controllers -> locadora.api.portasEntrada "Chama os casos de uso por"
        locadora.api.agendador -> locadora.api.portasEntrada "Chama enviar_lembretes_de_devolucao() por"
        locadora.api.portasEntrada -> locadora.api.servicos "São implementadas pelos"
        locadora.api.servicos -> locadora.api.dominio "Usa as entidades e regras do"
        locadora.api.servicos -> locadora.api.portasSaida "Depende só das"

        locadora.api.portasSaida -> locadora.api.repositorios "É implementada pelos"
        locadora.api.portasSaida -> locadora.api.pagamento "É implementada pelo"
        locadora.api.portasSaida -> locadora.api.email "É implementada pelo"
        locadora.api.portasSaida -> locadora.api.compartilhador "É implementada pelo"
        locadora.api.portasSaida -> locadora.api.criptografia "É implementada pela"

        locadora.api.repositorios -> locadora.banco "Lê e grava em" "SQL"
        locadora.api.pagamento -> gatewayPagamento "Seria a integração com o" "HTTPS"
        locadora.api.email -> servicoEmail "Seria a integração com o" "SMTP"
        locadora.api.compartilhador -> redesSociais "Monta links para as"

        locadora.api.composicao -> locadora.api.servicos "Cria e injeta os adaptadores nos"

        # ---------------------------------------------------------------- implantação local

        deploymentEnvironment "Desenvolvimento" {
            deploymentNode "Computador do desenvolvedor" "" "macOS, Linux ou Windows" {
                deploymentNode "Navegador" "" "Chrome, Firefox ou Safari" {
                    containerInstance locadora.web
                }
                deploymentNode "Vite dev server" "Serve o frontend e repassa /api para a API." "Node.js 20, porta 5173" {
                    infrastructureNode "Proxy /api" "Repassa /api/* para http://localhost:8080" "Vite proxy"
                }
                deploymentNode "Uvicorn" "Servidor da API, iniciado com: uv run python -m locadora" "Python 3.13, porta 8080" {
                    containerInstance locadora.api
                }
                deploymentNode "Arquivo locadora.db" "" "SQLite, recriado a cada inicialização" {
                    containerInstance locadora.banco
                }
            }
        }
    }

    views {
        systemContext locadora "1-Contexto" "Nível 1: quem usa a Locadora de Jogos e com quais sistemas ela conversa." {
            include * cliente
            autoLayout lr 300 200
        }

        container locadora "2-Containers" "Nível 2: as partes que rodam separadas. O frontend e a API rodam em terminais diferentes." {
            include *
            autoLayout lr 300 200
        }

        component locadora.api "3-Componentes-API" "Nível 3: a API por dentro (arquitetura hexagonal). As setas seguem o caminho da chamada; no código, todo adaptador depende do core e o core não conhece nenhum adaptador." {
            include *
            autoLayout lr 200 120
        }

        dynamic locadora.api "4-Fluxo-adicionar-jogo" "Fluxo: o atendente adiciona um jogo à locação." {
            atendente -> locadora.web "Escolhe Minecraft no PC por 7 dias e clica em Adicionar à locação"
            locadora.web -> locadora.api.controllers "POST /locacoes/3/jogos"
            locadora.api.controllers -> locadora.api.portasEntrada "LocacaoService.adicionar_jogo_a_locacao(3, ...)"
            locadora.api.portasEntrada -> locadora.api.servicos "ServicoDeLocacao.adicionar_jogo_a_locacao()"
            locadora.api.servicos -> locadora.api.dominio "locacao.adicionar_jogo() e retirar_do_estoque(); preço com 10% de desconto"
            locadora.api.servicos -> locadora.api.portasSaida "RepositorioDeJogo.salvar() e RepositorioDeLocacao.salvar()"
            locadora.api.portasSaida -> locadora.api.repositorios "RepositorioDeLocacaoSql e RepositorioDeJogoSql"
            locadora.api.repositorios -> locadora.banco "UPDATE jogo_plataforma, INSERT item_locacao"
            autoLayout lr 200 150
        }

        dynamic locadora.api "5-Fluxo-pagamento" "Fluxo: pagamento e e-mail de confirmação." {
            atendente -> locadora.web "Clica em Receber pagamento"
            locadora.web -> locadora.api.controllers "POST /locacoes/3/pagamento"
            locadora.api.controllers -> locadora.api.portasEntrada "LocacaoService.pagar_locacao(3)"
            locadora.api.portasEntrada -> locadora.api.servicos "ServicoDeLocacao.pagar_locacao()"
            locadora.api.servicos -> locadora.api.dominio "locacao.pagar(): ABERTA vira PAGA"
            locadora.api.servicos -> locadora.api.portasSaida "GatewayDePagamento.processar()"
            locadora.api.portasSaida -> locadora.api.pagamento "GatewayDePagamentoFake aprova"
            locadora.api.servicos -> locadora.api.portasSaida "RepositorioDeLocacao.salvar()"
            locadora.api.portasSaida -> locadora.api.repositorios "RepositorioDeLocacaoSql"
            locadora.api.servicos -> locadora.api.portasSaida "ServicoDeNotificacao.enviar(confirmação)"
            locadora.api.portasSaida -> locadora.api.email "NotificacaoPorEmailFake"
            locadora.api.email -> servicoEmail "Envia o e-mail"
            autoLayout lr 200 150
        }

        deployment locadora "Desenvolvimento" "6-Implantacao-local" "Como o sistema roda na máquina para a apresentação." {
            include *
            autoLayout lr 250 150
        }

        styles {
            element "Element" {
                color #ffffff
                fontSize 22
            }
            element "Person" {
                shape Person
                background #08427b
                stroke #052e56
            }
            element "Software System" {
                background #1168bd
                stroke #0b4884
            }
            element "Externo" {
                background #999999
                stroke #6b6b6b
            }
            element "Container" {
                background #438dd5
                stroke #2e6295
            }
            element "Navegador" {
                shape WebBrowser
            }
            element "Banco" {
                shape Cylinder
            }
            element "Component" {
                background #85bbf0
                stroke #5d82a8
                color #000000
            }
            element "Porta" {
                shape Hexagon
                background #f5b841
                stroke #b8862b
                color #000000
            }
            element "Core" {
                background #1168bd
                stroke #0b4884
                color #ffffff
            }
            element "Configuracao" {
                background #e0e0e0
                stroke #9e9e9e
                color #000000
                shape RoundedBox
            }
            element "Infrastructure Node" {
                background #ffffff
                color #000000
            }
            element "Deployment Node" {
                color #000000
            }
            element "Group:Core (hexágono)" {
                color #0b4884
                stroke #0b4884
                strokeWidth 4
            }
            element "Group:Adaptadores de entrada" {
                color #2e6295
                stroke #2e6295
            }
            element "Group:Adaptadores de saída" {
                color #2e6295
                stroke #2e6295
            }
            relationship "Relationship" {
                fontSize 20
                color #444444
                thickness 2
            }
        }
    }

    configuration {
        scope softwaresystem
    }
}
