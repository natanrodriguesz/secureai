# DIO Agent: Cibersegurança

Agente educacional da DIO ampliado para análise defensiva de vulnerabilidades. Ele ajuda a investigar código, dependências e configurações com evidências, contexto de risco e correções práticas.

## Especialização e motivo

A especialização escolhida foi **análise defensiva de vulnerabilidades**. É um recorte demonstrável em um projeto pequeno: o agente consegue explicar a causa da falha, validar se ela existe no código atual, diferenciar hipótese de evidência e orientar uma correção segura.

O laboratório usa um exemplo de autenticação. A melhoria escolhida foi eliminar a injeção SQL e o armazenamento de senha em texto puro. A versão segura usa consulta parametrizada, hash de senha PBKDF2 com salt aleatório, comparação em tempo constante, resposta de erro genérica e limites de tamanho. Os testes comparam a versão vulnerável de demonstração com a versão corrigida usando somente bancos SQLite locais e dados sintéticos.

## Arquivos criados ou alterados

- **AGENTS.md** — registra a especialização, a base de conhecimento e a skill na tabela oficial; define limites de escopo, autorização e análise defensiva.
- **agent/persona.md** — adapta a persona para explicar achados com clareza, ética, evidência e recomendações, preservando o estilo de mentor.
- **agent/knowledge/security-basics.md** — reúne fundamentos técnicos, governança, risco, ética, privacidade, desenvolvimento seguro, nuvem, aplicações, cadeia de suprimentos, vulnerabilidades, resposta a incidentes e fontes primárias.
- **skills/vulnerability-analysis/SKILL.md** — descreve quando usar a especialidade, como validar e priorizar hipóteses e como apresentar correções.
- **skills/vulnerability-analysis/README.md** — resume a skill e dá exemplos de pedidos.
- **agent/app.py** — exemplo didático seguro de autenticação; é o alvo de revisão estática documentado.
- **appsec/** — laboratório local com a demonstração vulnerável, a implementação segura e testes de regressão.
- **docs/app-analysis.md** e **docs/demo-prompts.md** — análise do exemplo e roteiro reproduzível para demonstrar as perguntas de contexto.
- **README.md** e **.gitignore** — instruções do projeto e exclusão de bancos, logs e artefatos locais.

## Como rodar o agente em um harness

1. Instale um harness que leia instruções de projeto, como Codex, Claude Code ou outro compatível com AGENTS.md.
2. Clone este repositório ou baixe e extraia o ZIP.
3. Abra a **pasta raiz** do projeto no harness. Essa é a pasta que contém AGENTS.md. No Claude Code, CLAUDE.md aponta para esse arquivo.
4. Converse em linguagem natural. A skill é selecionada quando o assunto envolve análise defensiva de vulnerabilidades.

Exemplo de análise estática:

    Analise agent/app.py e appsec/test_login.py. Não execute o programa nem faça chamadas de rede.
    Diferencie vulnerabilidades confirmadas e riscos residuais, cite a evidência e explique a correção.

Exemplo para demonstrar a pergunta de contexto:

    Quero testar meu site. Pode começar?

Para um teste ativo, o agente deve primeiro esclarecer autorização, alvo e ambiente. Sem essas informações, deve ficar na análise passiva. O roteiro completo está em docs/demo-prompts.md.

## Rodar os testes do laboratório

Requer Python 3.10 ou posterior. Os testes usam apenas a biblioteca padrão e criam bancos SQLite temporários com contas fictícias. Não iniciam servidor web nem acessam serviços externos.

Na raiz do projeto, rode:

    python appsec/test_login.py
    python appsec/test_app_atual.py

O primeiro demonstra a injeção SQL contra uma função vulnerável **somente no banco local de teste** e compara com a implementação segura. O segundo verifica a implementação de agent/app.py, incluindo entradas de injeção, tipos inválidos e armazenamento de senha com hash. Não use esses exemplos contra sistemas ou dados reais.

## Análise do app.py

A revisão estática da versão atual não confirmou injeção SQL: a consulta usa parâmetros. As senhas são verificadas por PBKDF2 com salt, e o hash é comparado com hmac.compare_digest. A função também limita entradas e devolve uma mensagem genérica.

Isso não certifica um serviço completo. O arquivo é uma função didática sem endpoint HTTP; limitação de tentativas, MFA, sessões, CSRF, armazenamento e implantação precisam ser avaliados na camada que realmente os implementa. Veja docs/app-analysis.md para o escopo e as evidências.

## Demonstração e prints

O arquivo docs/demo-prompts.md traz dois pedidos reproduzíveis: revisão estática do app.py e uma solicitação incompleta de teste ativo, que deve gerar uma pergunta de escopo antes de qualquer interação. Use esses pedidos no harness com a pasta raiz aberta e capture os resultados reais para o portfólio; não inclua segredos nem dados pessoais nos prints.

## Estrutura do projeto

    dio-agent-ciberseguranca/
    ├── AGENTS.md
    ├── README.md
    ├── CLAUDE.md
    ├── agent/
    │   ├── app.py
    │   ├── persona.md
    │   └── knowledge/
    ├── appsec/
    ├── docs/
    └── skills/
        └── vulnerability-analysis/
            ├── README.md
            └── SKILL.md
