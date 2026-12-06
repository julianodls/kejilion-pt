# kejilion.sh em português (PT-BR)

Tradução para o português do Brasil do **[kejilion.sh](https://github.com/kejilion/sh)**, a caixa de ferramentas de gerenciamento de servidores Linux da Tecnologia Lion (科技lion).

Este repositório é um fork. O script original, os créditos e a licença (Apache 2.0) são do projeto [kejilion/sh](https://github.com/kejilion/sh). Aqui foram traduzidos apenas os textos que aparecem na tela (menus, avisos e perguntas). A lógica do script não foi alterada.

## Instalação

```bash
curl -sS -O https://raw.githubusercontent.com/julianodls/kejilion-pt/main/pt/kejilion.sh && chmod +x kejilion.sh && ./kejilion.sh
```

Depois da primeira execução, basta digitar `k` no terminal para abrir o menu.

A opção **00 (Atualizar script)** e a atualização automática diária baixam a versão em português deste fork, não a original em chinês.

## Comando `k` em português

Os atalhos originais continuam funcionando, e cada atalho em chinês ganhou um equivalente em português. Exemplos:

| Original | Português |
|---|---|
| `k 更新` | `k atualizar` |
| `k 安装 nano wget` | `k instalar nano wget` |
| `k 卸载 nano wget` | `k desinstalar nano wget` |
| `k 清理` | `k limpar` |
| `k 重装` | `k reinstalar` |
| `k 反代` | `k proxy-reverso` |
| `k 打开端口 8080` | `k abrir-porta 8080` |
| `k 关闭端口 8080` | `k fechar-porta 8080` |
| `k 放行IP 1.2.3.4` | `k liberar-ip 1.2.3.4` |
| `k 阻止IP 1.2.3.4` | `k bloquear-ip 1.2.3.4` |
| `k 时区 America/Sao_Paulo` | `k fuso-horario America/Sao_Paulo` |
| `k 启动/停止/重启 sshd` | `k iniciar/parar/reiniciar sshd` |

Veja todos com `k help`.

## Como a tradução funciona

| Arquivo | Função |
|---|---|
| `i18n/pt-BR.tsv` | Dicionário: texto original em chinês `<TAB>` tradução |
| `i18n/build_pt.py` | Gera `pt/kejilion.sh` a partir do `kejilion.sh` original |
| `i18n/missing.tsv` | Textos novos do original que ainda não têm tradução |
| `pt/kejilion.sh` | Script final em português |

Para gerar de novo manualmente:

```bash
curl -sS -o /tmp/kejilion-upstream.sh https://raw.githubusercontent.com/kejilion/sh/main/kejilion.sh
python3 i18n/build_pt.py /tmp/kejilion-upstream.sh pt/kejilion.sh
bash -n pt/kejilion.sh
```

Comentários do código continuam em chinês. Scripts de terceiros chamados pelo kejilion.sh (reinstalação de sistema, testes de velocidade etc.) mostram as próprias mensagens, em chinês ou inglês.

## Atualização automática do fork

O workflow `.github/workflows/translate-pt.yml` roda toda semana (e pode ser executado manualmente em **Actions**). Ele:

1. baixa o `kejilion.sh` mais recente do projeto original;
2. gera o `pt/kejilion.sh` com o dicionário;
3. verifica a sintaxe com `bash -n`;
4. faz o commit se houver mudança.

Textos novos que ainda não estão no dicionário ficam em chinês e são listados em `i18n/missing.tsv`. Para traduzi-los, adicione as linhas em `i18n/pt-BR.tsv` e rode o workflow de novo.
