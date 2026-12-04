# Migração pós-quântica da Ethereum: revisão, sugestões e código de referência

**Um olhar independente sobre a transição da Ethereum para criptografia resistente a computadores quânticos, com código que funciona: verificador de assinaturas SLH-DSA (FIPS 205) em Solidity, conta inteligente híbrida ECDSA + pós-quântica, verificador de exposição de endereços e custos de gas medidos.**

> **Status: contribuição não oficial da comunidade.** Sem vínculo com a Ethereum Foundation nem com equipes de clientes. A Ethereum já tem um roteiro pós-quântico oficial; este repositório comenta esse roteiro e acrescenta código e medições. Foi redigido com auxílio de IA e não foi auditado. Não use os contratos com fundos reais. Não é recomendação de investimento.

🇺🇸 [Read in English](README.md)

## Por que isso existe

Em 2 de dezembro de 2026 a NSA pediu adoção mais rápida de criptografia pós-quântica, citando descobertas divulgadas por empresas de IA. Segundo a imprensa, não nomeou nenhum algoritmo quebrado nem descreveu ameaça imediata ([fontes](docs/sources.md)).

Toda conta da Ethereum que já enviou uma transação tem a chave pública exposta na rede, e os validadores usam chaves públicas por desenho. Os desenvolvedores da Ethereum já trabalham nisso (EIP-8141, assinaturas baseadas em hash para validadores, EIP-8425). Este repositório acrescenta três coisas:

1. **Mede a opção conservadora.** Implementa em Solidity a assinatura baseada em hash padronizada pelo NIST e informa quanto custa na rede de hoje.
2. **Mostra uma conta híbrida completa.** Toda ação exige uma assinatura ECDSA e uma SLH-DSA, com testes para cada forma de falha.
3. **Registra sugestões** de um leitor externo, com os argumentos e os pontos fracos de cada uma.

## Resultados medidos

| Operação | Gas |
|---|---:|
| Verificação SLH-DSA-SHA2-128s, transação inteira | 990.989 |
| Conta híbrida: transferência de ETH com as duas assinaturas | 1.107.591 |
| Tamanho da assinatura | 7.856 bytes |

Variantes otimizadas para a EVM custam entre cerca de 94 mil e 190 mil gas, mas não são os parâmetros do padrão FIPS 205 que carteiras físicas e módulos de segurança estão sendo construídos para produzir.

## Como rodar

```bash
npm install
```

```bash
npm run compile
```

```bash
pip install -e ".[test]"
```

```bash
pytest -q
```

## Documentos (em inglês)

- [Modelo de ameaças](docs/threat-model.md)
- [O que a Ethereum já está fazendo](docs/landscape.md)
- [Sugestões](docs/suggestions.md)
- [Conta híbrida: desenho, custos e limites](docs/hybrid-account.md)
- [Perguntas frequentes](docs/faq.md)
- [Fontes e níveis de confiança](docs/sources.md)

Palavras-chave: Ethereum resistente a computação quântica, criptografia pós-quântica Ethereum, Ethereum é segura contra computador quântico, carteira Ethereum pós-quântica, verificador SLH-DSA Solidity.
