#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera pt/kejilion.sh (PT-BR) a partir do kejilion.sh original (chinês).

Como funciona
-------------
1. Encontra cada "trecho de texto" com chinês (sequência de caracteres sem
   delimitadores de código como aspas, $, {}, ;, |, # ...).
2. Troca o trecho pela tradução do dicionário i18n/pt-BR.tsv.
   - Comentários (texto depois de '#') não são traduzidos.
   - Trechos sem tradução ficam em chinês e são listados em
     i18n/missing.tsv para serem traduzidos depois.
3. Nos 'case' do comando k (ex.: `update|更新)`), o apelido chinês é mantido
   e um apelido em português é adicionado (ex.: `update|更新|atualizar)`).
4. As URLs de autoatualização passam a apontar para este fork.

Uso:  python3 i18n/build_pt.py [entrada] [saida]
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICT_FILE = os.path.join(ROOT, 'i18n', 'pt-BR.tsv')
MISSING_FILE = os.path.join(ROOT, 'i18n', 'missing.tsv')

FORK_REPO = os.environ.get('PT_FORK_REPO', 'julianodls/kejilion-pt')
FORK_BRANCH = os.environ.get('PT_FORK_BRANCH', 'main')

CH = re.compile(r'[一-鿿]')
RUN = re.compile(r'[^\t\n"\'`$\\{}\[\];|<>=&*#@^~]+')

# Apelidos em português para os subcomandos do "k"
ALIASES = {
    '安装': 'instalar', '卸载': 'desinstalar', '更新': 'atualizar',
    '清理': 'limpar', '重装': 'reinstalar', '内核优化': 'otimizar-kernel',
    '回收站': 'lixeira', '备份': 'backup', '远程连接': 'conexao-remota',
    '远程同步': 'sincronizacao-remota', '硬盘管理': 'discos',
    '反代': 'proxy-reverso', '负载均衡': 'balanceamento',
    'L4负载均衡': 'balanceamento-l4', '时区': 'fuso-horario',
    '体检': 'diagnostico', '测试': 'teste', '打开端口': 'abrir-porta',
    '关闭端口': 'fechar-porta', '放行IP': 'liberar-ip', '阻止IP': 'bloquear-ip',
    '防火墙': 'firewall', '命令收藏夹': 'favoritos', '状态': 'status',
    '启动': 'iniciar', '停止': 'parar', '重启': 'reiniciar',
    '开机启动': 'iniciar-com-sistema', '容器': 'conteiner', '镜像': 'imagem',
}

# Frases inteiras que o segmentador não consegue separar sozinho
PRE_REPLACE = {
    '访问地址后面带 /#/admin 访问管理员页面':
        'Acesse o endereço com /#/admin no final para abrir o painel do administrador',
}

CASE_LINE = re.compile(r'^(\s*)([^\s"\'()#]+)\)(.*)$', re.S)


def load_dict():
    d = {}
    with open(DICT_FILE, encoding='utf-8') as f:
        for line in f:
            line = line.rstrip('\n')
            if not line or line.startswith('#') or '\t' not in line:
                continue
            k, v = line.split('\t', 1)
            d[k] = v
    return d


def runs(text):
    for m in RUN.finditer(text):
        s = m.group(0)
        if not CH.search(s):
            continue
        st = m.start() + len(s) - len(s.lstrip())
        en = m.end() - (len(s) - len(s.rstrip()))
        j = m.start() - 1
        while j >= 0 and text[j] == ' ':
            j -= 1
        if j >= 0 and text[j] == '#' and not (j > 0 and text[j - 1] == '\t'):
            continue  # comentário (exceto '<TAB># texto', usado em listas exibidas)
        yield st, en, text[st:en]


COLOR_TAIL = re.compile(r'(?:\$\{gl_\w+\}|\\033\[[0-9;]*m|\\e\[[0-9;]*m)+$')
COLOR_HEAD = re.compile(r'^(?:\$\{gl_\w+\}|\\033\[[0-9;]*m|\\e\[[0-9;]*m)+')


def _is_word(c):
    return c.isalnum() or c in '_)%'


def spaced(text, st, en, t):
    """Chinês não usa espaços entre palavras; em português é preciso
    separar o texto traduzido de variáveis/palavras vizinhas."""
    if not t:
        return t
    before = COLOR_TAIL.sub('', text[:st])
    after = COLOR_HEAD.sub('', text[en:])
    if before and _is_word(before[-1]) and t[0].isalnum():
        t = ' ' + t
    ends_v = t == 'v' or t.endswith(' v')  # "versão v$x"
    if after and not ends_v and (after[0].isalnum() or after[0] == '$') and (t[-1].isalnum() or t[-1] in ':.!?'):
        t = t + ' '
    return t


def translate_text(text, d, missing):
    out, last = [], 0
    for st, en, s in runs(text):
        out.append(text[last:st])
        if s in d:
            out.append(spaced(text, st, en, d[s]))
        else:
            out.append(s)
            missing[s] = missing.get(s, 0) + 1
        last = en
    out.append(text[last:])
    return ''.join(out)


def translate_case_line(line, d, missing):
    m = CASE_LINE.match(line)
    if not m or not CH.search(m.group(2)):
        return None
    indent, pattern, rest = m.groups()
    alts = pattern.split('|')
    if len(alts) > 1:
        # apelido do comando k: mantém o chinês e adiciona o português
        new = list(alts)
        for a in alts:
            if CH.search(a):
                alias = ALIASES.get(a)
                if alias and alias not in new:
                    new.append(alias)
                elif not alias:
                    missing['[alias] ' + a] = 1
    else:
        # valor comparado (ex.: status traduzido): traduz direto
        t = d.get(alts[0])
        if t is None or re.search(r'\s', t):
            missing.setdefault(alts[0], 1)
            new = alts
        else:
            new = [t]
    return indent + '|'.join(new) + ')' + translate_text(rest, d, missing)


TWO_COL = re.compile(
    r'^(\s*echo -e "(?:\$\{gl_\w+\})?\d+\.\s*(?:\$\{gl_\w+\})?)'
    r'((?:[^"$]|\$\{gl_\w+\})*?(?:\$\{gl_\w+\}|[^\s"$]))(\s{2,})((?:\$\{gl_\w+\})?\d+\.\s*(?:\$\{gl_\w+\})?[^"]*"\s*)$')
COL_WIDTH = 46
# linhas da ajuda do comando k:  echo "Descrição      k comando"
K_HELP = re.compile(r'^(\s*echo ")([^"$]*?\S)(\s{2,})(k(?: [^"]*)?"\s*)$')


def align_two_columns(line):
    """Realinha menus de duas colunas (o original conta caracteres chineses
    como largura dupla; em português a largura é simples)."""
    m = K_HELP.match(line.rstrip('\n'))
    if m:
        head, first, _, rest = m.groups()
        return head + first + ' ' * max(2, 36 - len(first)) + rest + '\n'
    m = TWO_COL.match(line.rstrip('\n'))
    if not m:
        return line
    head, first, _, rest = m.groups()
    num = re.sub(r'\$\{gl_\w+\}', '', head.split('"', 1)[1])
    visible = re.sub(r'\$\{gl_\w+\}', '', first)
    pad = max(2, COL_WIDTH - len(num) - len(visible))
    return head + first + ' ' * pad + rest + '\n'


def rewrite_urls(text):
    raw = f'raw.githubusercontent.com/{FORK_REPO}/{FORK_BRANCH}/pt/kejilion.sh'
    up = 'raw.githubusercontent.com/kejilion/sh/main/'
    # verificação de versão, atualização manual e atualização automática (cron)
    text = text.replace(up + 'kejilion.sh | grep -o \'sh_v=', raw + ' | grep -o \'sh_v=')
    text = text.replace(up + 'cn/kejilion.sh"', raw + '"')
    text = text.replace('download_url="${gh_proxy}' + up + 'kejilion.sh"',
                        'download_url="${gh_proxy}' + raw + '"')
    text = text.replace('${cron_proxy}' + up + 'kejilion.sh &&',
                        '${cron_proxy}' + raw + ' &&')
    return text


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'kejilion.sh')
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'pt', 'kejilion.sh')
    d = load_dict()
    missing = {}
    out = []
    with open(src, encoding='utf-8') as f:
        for line in f:
            for k, v in PRE_REPLACE.items():
                if k in line:
                    line = line.replace(k, v)
            if not CH.search(line):
                out.append(line)
                continue
            if line.lstrip().startswith('#'):
                out.append(line)
                continue
            t = translate_case_line(line, d, missing)
            t = t if t is not None else translate_text(line, d, missing)
            out.append(align_two_columns(t))
    text = rewrite_urls(''.join(out))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(text)
    os.chmod(dst, 0o755)
    with open(MISSING_FILE, 'w', encoding='utf-8') as f:
        f.write('# Textos sem tradução (preencha em pt-BR.tsv): original<TAB>ocorrências\n')
        for k in sorted(missing):
            f.write(f'{k}\t{missing[k]}\n')
    print(f'{dst}: {len(d)} entradas no dicionário, {len(missing)} textos sem tradução')


if __name__ == '__main__':
    main()
