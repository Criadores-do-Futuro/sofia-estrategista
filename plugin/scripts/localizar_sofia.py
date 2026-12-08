#!/usr/bin/env python3
"""Diz onde ler a ficha de um formato e os princípios da Sofia, sem copiar nada.

O método do curso mora no conector Sofia Estrategista e só chega depois do login: o plugin não traz as fichas.
Sem acervo, o script devolve as peças que a Sofia pede ao `sofia_metodo` (a ficha do formato, os princípios e,
com --estrutura, a estrutura). Com um acervo seu (--acervo, SOFIA_ACERVO_DIR ou BEDITOR_SOFIA_DIR, uma pasta
com references/principios.md e references/formatos/), devolve o caminho dos arquivos dele.
"""
import argparse
import json
import os
import sys
from pathlib import Path

FERRAMENTA = 'sofia_metodo'
NOME = set('abcdefghijklmnopqrstuvwxyz0123456789-')


def acervo_padrao(ambiente=None):
    """A pasta do acervo nas variáveis de ambiente, ou None: sem acervo, o método vem do conector."""
    ambiente = os.environ if ambiente is None else ambiente
    for chave in ('SOFIA_ACERVO_DIR', 'BEDITOR_SOFIA_DIR'):
        if ambiente.get(chave):
            return Path(ambiente[chave])
    return None


def _nome_valido(nome: str, rotulo: str) -> None:
    if not nome or any(c not in NOME for c in nome):
        raise ValueError(f'Informe o nome {rotulo} em minúsculas, com hífens.')


def pecas_do_metodo(formato: str, estrutura: str | None = None) -> dict:
    """As peças do `sofia_metodo` que a etapa pede: a ficha do formato, os princípios e a estrutura."""
    _nome_valido(formato, 'do formato')
    pecas = [f'formatos/{formato}', 'principios']
    if estrutura:
        _nome_valido(estrutura, 'da estrutura')
        pecas.append(f'estruturas-de-roteiro/{estrutura}')
    return {
        'ferramenta': FERRAMENTA,
        'pecas': pecas,
        'como': f'Chame {FERRAMENTA} com cada peça, uma vez por conversa. Precisa do conector Sofia Estrategista '
                'ligado e com login; se o pacote da escrita já trouxe o formato e a estrutura do card, não peça de novo.',
    }


def localizar(root: Path, formato: str) -> dict:
    """Os caminhos da ficha e dos princípios num acervo local seu."""
    root = root.expanduser().resolve(strict=True)
    _nome_valido(formato, 'da ficha')
    principles = root / 'references' / 'principios.md'
    sheet = root / 'references' / 'formatos' / (formato + '.md')
    for path in (principles, sheet):
        if not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError(f'Ficha ausente ou fora do acervo: {path}')
    return {'principios': str(principles.resolve()), 'formato': str(sheet.resolve())}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('formato', help='Ex.: dinamismo, tela-dividida')
    p.add_argument('--estrutura', help='Ex.: ihc, aida')
    p.add_argument('--acervo', help='Pasta sua com references/principios.md e references/formatos/')
    a = p.parse_args()
    acervo = Path(a.acervo) if a.acervo else acervo_padrao()
    try:
        resultado = localizar(acervo, a.formato) if acervo else pecas_do_metodo(a.formato, a.estrutura)
    except (ValueError, OSError) as exc:
        print(f'Não foi possível localizar as fichas: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
