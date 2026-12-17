# Revisão estática do exemplo de autenticação

## Escopo

Revisão dos arquivos locais agent/app.py e appsec/test_login.py. Esta análise é estática: não inicia aplicação, não envia tráfego e não acessa sistemas externos.

## Conclusão

Não encontrei injeção SQL confirmada na versão atual de agent/app.py. A busca usa parâmetro (agent/app.py, linha 65), de modo que o valor de usuário não é concatenado ao comando SQL.

## Controles que aparecem no código

- A função hash_senha usa PBKDF2-HMAC-SHA256 com salt aleatório de 16 bytes (agent/app.py, linhas 7 e 13–21).
- A função verificar_senha limita o número de iterações aceito e compara o digest com hmac.compare_digest (linhas 24–42).
- A consulta SQL usa marcador ? e tupla de parâmetros (linha 65).
- Falhas do banco retornam mensagem genérica, e conexões são fechadas no bloco finally (linhas 58–68).
- Limites de tamanho e tipo reduzem entradas inesperadas (linhas 50–57).
- Para usuário inexistente, um hash fictício segue o caminho de verificação de senha e a resposta continua genérica (linhas 45–47 e 73–76).

## Demonstração controlada

appsec/test_login.py contém a função fazer_login_vulneravel, que concatena usuário e senha com f-string em uma consulta SQL (linhas 20–26). Ela existe para demonstrar a causa da falha num banco SQLite temporário com contas sintéticas. A função segura do mesmo teste nega as tentativas de injeção.

Esse trecho vulnerável é exclusivamente didático. Não o use contra serviços ou dados reais.

## Limites e próximos passos

agent/app.py é uma função didática, não um serviço web completo. Esta revisão não avalia rotas HTTP, sessão, MFA, proteção contra CSRF, limitação de tentativas, configuração de servidor, migração de banco ou implantação. Se esses componentes existirem, revise-os no contexto autorizado.

As 600 mil iterações configuradas devem ser avaliadas no hardware e na biblioteca usados pelo sistema real, equilibrando custo de verificação e experiência do usuário. Um serviço exposto também precisa de controles contra abuso de tentativas na camada responsável pelo endpoint.

## Como reproduzir

Na raiz do repositório, execute python appsec/test_login.py e python appsec/test_app_atual.py. Ambos usam somente SQLite local e dados fictícios; nenhum servidor ou serviço externo é consultado.
