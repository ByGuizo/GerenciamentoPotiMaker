# Implantação do PotiMaker

A produção roda no **CapRover do IFRN**, no endereço **https://potimaker.cang.ifrn.edu.br**. A equipe de redes do IFRN cuida do servidor, do
HTTPS e do banco MySQL. O projeto traz tudo o que o CapRover precisa para montar o
sistema sozinho a cada atualização da branch `main`.

## 1. Como funciona

| Arquivo | Papel |
|---|---|
| `captain-definition` | Diz ao CapRover para montar a imagem pelo `Dockerfile`. |
| `Dockerfile` | Imagem `python:3.13-slim`: instala o `requirements.txt` e roda o `collectstatic`. Já define `DJANGO_SETTINGS_MODULE=sistemapotimaker.settings.prod`. |
| `deploy/iniciar.sh` | Roda a cada início do container: `migrate`, `createcachetable` e o `gunicorn` na porta 80 (2 processos × 2 threads). |
| `.gitattributes` | Mantém o `iniciar.sh`, o `Dockerfile` e o `captain-definition` com quebra de linha LF. Com CRLF (padrão do Windows), o container não sobe. |
| `.dockerignore` | Impede que `.env`, `venv`, banco local e logs entrem na imagem. |

As configurações ficam em `sistemapotimaker/settings/`:

- `base.py`: o que vale para todos os ambientes;
- `dev.py`: usado pelo `python manage.py` (modo de desenvolvimento ligado, SQLite);
- `prod.py`: usado no container e no `wsgi.py`. Liga o MySQL e o HTTPS, serve os arquivos estáticos pelo WhiteNoise (o nginx do CapRover só repassa as requisições) e guarda no banco os limites de tentativas de login e de cadastro (tabela `cache_potimaker`). Assim os limites valem para todos os processos e não zeram a cada atualização.

Nenhum dado sensível fica no código: tudo vem das variáveis de ambiente (seção 3).

## 2. Primeira implantação

1. Deixar na `main` o código a ser publicado. **A partir do webhook, todo push na `main` publica o sistema.**
2. Gerar um token de acesso ao repositório (somente leitura) e mandar à equipe de redes os dados da seção 4.
3. Gerar a chave secreta de produção e mandar as variáveis da seção 3:
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(50))"
   ```
   Use uma chave nova, que nunca tenha aparecido no GitHub nem em outro ambiente.
4. Depois do primeiro build, cadastrar no GitHub o webhook recebido (Settings › Webhooks).
5. Criar o primeiro coordenador no console do app no CapRover (pede usuário, matrícula e senha):
   ```bash
   python manage.py createsuperuser
   ```
6. Conferir no console:
   ```bash
   python manage.py check --deploy
   ```
   Enquanto `DJANGO_HSTS_SECONDS` for `0`, deve aparecer só o aviso de HSTS.

## 3. Variáveis de ambiente

Cadastradas no painel do app no CapRover. O modelo comentado está em `.env.example`.

| Variável | Valor |
|---|---|
| `DJANGO_SECRET_KEY` | a chave gerada no passo 3 (secreta) |
| `DJANGO_ALLOWED_HOSTS` | `potimaker.cang.ifrn.edu.br` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | `https://potimaker.cang.ifrn.edu.br` |
| `DJANGO_CONFIAR_X_REAL_IP` | `True` (o nginx do CapRover envia o IP do visitante no `X-Real-IP`) |
| `DJANGO_SSL_REDIRECT` | `True` (`False` só enquanto o HTTPS não estiver ativo) |
| `DJANGO_HSTS_SECONDS` | `0` no começo; `31536000` depois que o HTTPS estiver estável |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | fornecidos pela equipe de redes (MySQL) |

O `DJANGO_SETTINGS_MODULE` não precisa ser cadastrado: o `Dockerfile` já define. Se
`DJANGO_ALLOWED_HOSTS` e `DJANGO_CSRF_TRUSTED_ORIGINS` ficarem vazias, o `prod.py` usa o
domínio `potimaker.cang.ifrn.edu.br`. Para mudar o endereço, basta preencher as duas.

## 4. O que pedir à equipe de redes

- **Repositório:** endereço `.git`, branch `main`, usuário do GitHub e o token (por canal seguro).
- **Domínio** `potimaker.cang.ifrn.edu.br`, com HTTPS e "Force HTTPS".
- **Porta do container:** 80.
- **Diretório persistente** `/app/logs`, onde fica o `seguranca.log`. Sem ele, o log se perde a cada atualização.
- **1 instância** do app.
- **nginx do app** enviando o IP do visitante e o protocolo:
  ```nginx
  proxy_set_header X-Real-IP $remote_addr;
  proxy_set_header X-Forwarded-Proto $scheme;
  ```
  Os limites de tentativas usam o `X-Real-IP`. Sem ele, todos os visitantes teriam o mesmo IP e um bloqueio valeria para todos.
- **Banco MySQL 8.0.13 ou mais novo**, `utf8mb4`, com todos os privilégios no banco do projeto. As migrations criam as tabelas, e o início do container cria a tabela `cache_potimaker`. A regra de usuário único sem diferenciar maiúsculas precisa do MySQL 8.0.13 ou mais novo.
- **Backup** do banco: confirmar a política do MySQL centralizado.
- Opcional: liberar `/admin/` só para a rede interna do campus.

Não há tarefas agendadas nem arquivos enviados pelos usuários.

## 5. Log de segurança

O sistema grava em `logs/seguranca.log` (no container, `/app/logs/seguranca.log`):

- os logins bloqueados;
- os cadastros novos e os bloqueados;
- as aprovações e as trocas de senha;
- as edições de membros e as mudanças na escala;
- as exclusões.

Cada registro diz quem fez e quando. Em produção as mesmas linhas, e os erros do Django, também aparecem nos logs do app no painel do CapRover.

## 6. Atualizar o sistema

Basta levar as mudanças para a `main` (merge do pull request). O CapRover monta a imagem
nova, e o container roda o `migrate` sozinho ao iniciar.

- Uma migration que remove coluna só deve ir para a `main` depois da atualização que deixou de usar a coluna, porque durante a troca de container o código antigo ainda responde por alguns segundos.
- O token do GitHub tem validade: renove antes de vencer e mande o novo à equipe de redes.

Antes de cada atualização, confira se há falha de segurança conhecida nas dependências,
num ambiente separado do projeto (o `pip-audit` não faz parte do sistema):

```bash
python -m venv /tmp/auditoria
/tmp/auditoria/bin/pip install pip-audit
/tmp/auditoria/bin/pip-audit -r requirements.txt
```

Se aparecer alguma vulnerabilidade, suba a versão indicada no `requirements.txt`.
