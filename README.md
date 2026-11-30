# 🎯 CV-Agents — Sistema de Inteligência de Empresas & Adaptação de Currículos com Memória Permanente

Ambiente de automação com **contexto e memória de longo prazo** para pesquisar empresas, reter aprendizados de entrevistas, gerenciar pacotes autônomos de candidatura e adaptar currículos com inteligência artificial e alta fidelidade em PDF.

---

## 🧠 Arquitetura de Memória de Longo Prazo

O `cv-agents` foi projetado para **nunca perder o contexto**, mesmo após semanas, meses, reinicializações ou compactação de sessões:

```text
c:\Projects\cv-agents\
├── AGENTS.md                           # 🏛️ REGRAS & MEMÓRIA MESTRE (Injetado automaticamente pelo Antigravity)
├── career-knowledge.md                 # 🧠 SSOT da carreira do candidato (fatos reais e métricas)
├── applications-tracker.md             # 📋 Painel mestre de candidaturas e histórico de status
├── questions-bank.md                   # ❓ Rascunhos de respostas; fatos precisam ser revalidados
├── memory/                             # 💾 MEMÓRIA VIVA & EVOLUTIVA DE LONGO PRAZO
│   ├── interview-learnings.md          # Aprendizados, perguntas reais de entrevistas e feedbacks
│   ├── salary-and-negotiations.md      # Histórico de faixas salariais, moedas (BRL/USD) e ofertas
│   └── target-preferences.md           # Preferências de carreira, stacks alvo e critérios de descarte
├── templates/                          # 🎨 Templates oficiais (Currículo A4 e Dossiê da Empresa)
├── scripts/                            # ⚙️ Scripts Playwright e geradores de PDF
└── reports/                            # 📦 Dossiês por empresa e pacotes por vaga
    └── <empresa>/
        ├── company-report.md           # Fonte consultada, data e lacunas identificadas
        └── jobs/<ano-mes_slug-da-vaga>/ # Currículo e materiais daquela candidatura
```

> **Como o Antigravity mantém a memória:** O arquivo [`AGENTS.md`](AGENTS.md) na raiz do projeto é a instrução mandatória e permanente do ecossistema. Qualquer agente ou subagente que abrir este projeto absorve imediatamente a identidade do sistema, a localização de todas as memórias e as regras de zero alucinação.

---

## 🔄 Fluxo dos Agentes

```mermaid
flowchart LR
    subgraph Passo 1: Inteligência da Empresa
        A["1. /company-report <URL>"] --> B["Playwright MCP"]
        B --> C["Registra conteúdo da página e marca lacunas"]
        C --> D["Cria pasta: reports/<empresa>/"]
        D --> E["Salva: company-report.md, .html e .pdf"]
    end

    subgraph Passo 2: Currículo Personalizado
        F["2. /new-opportunity <Vaga>"] --> G["Checa dossiê, validade e duplicidade"]
        G --> H["Cruza requisitos com fatos confirmados da carreira"]
        H --> I["Gera materiais e fact-check.md"]
        I --> J["Revisa fatos; salva em reports/<empresa>/jobs/<vaga>/"]
        J --> K["Atualiza tracker; banco de respostas após confirmação"]
    end

    E -.-> G
```

---

### 🟢 Passo 1: `/company-report` (Dossiê da Empresa Pré-Entrevista)

```text
/company-report https://site-da-empresa.com
```

- Acessa a página institucional indicada via **Playwright MCP**.
- O script automatiza a extração de metadados, títulos e menções visíveis na página consultada. O relatório registra essa URL e a data da análise.
- Informações ausentes ficam como **“Não identificado nas fontes consultadas”**. Títulos não são classificados automaticamente como produtos, e menções técnicas não são tratadas como validação independente.
- Não infere história, produtos, clientes, liderança, setor ou estratégia a partir de texto genérico ou padrões do mercado.
- O nome pode ser informado no comando ou inferido do domínio; o setor só é preenchido quando informado. Se a coleta do site falhar, a geração do relatório é interrompida.
- Cria `reports/<empresa>/company-report.html`, `company-report.md` e `company-report.pdf`. O dossiê é um resumo da página consultada, não uma pesquisa independente de notícias ou fontes externas.

---

### 🔵 Passo 2: `/new-opportunity` (Currículo & Kit Completo com Contexto Estratégico)

```text
/new-opportunity [cole a descrição da vaga aqui]
```

- **Consome o Dossiê:** Lê `reports/<empresa>/company-report.md` como contexto de empresa, respeitando as fontes e lacunas registradas.
- **Entrada e contexto:** Usa a descrição da vaga fornecida. Verifica o dossiê da empresa, sua validade (até 60 dias recente; 61–90 dias com aviso; acima de 90 dias expirado) e possíveis candidaturas duplicadas. Se o dossiê estiver ausente ou expirado, informa o usuário para decidir se atualiza ou prossegue sem ele.
- **Calibração factual:** Compara requisitos com evidências de [`career-knowledge.md`](career-knowledge.md) ou fatos confirmados explicitamente pelo usuário. A vaga, o dossiê, respostas antigas e currículos gerados anteriormente não comprovam experiência. Lacunas são omitidas ou submetidas à confirmação; métricas permanecem ligadas à experiência original e nunca são inventadas.
- **Pitch de Abordagem & Perguntas de Triagem:** Gera abordagem personalizada sem apresentar inferências como fatos e responde perguntas de formulário usando apenas fatos confirmados do candidato.
- **Revisão factual:** Inclui `fact-check.md` com as afirmações materiais, suas fontes e status (`confirmado`, `omitido` ou `aguardando confirmação`). Afirmações pendentes não podem aparecer nos materiais finais.
- **Entregáveis:** Currículo em PDF no padrão A4 ([template oficial](templates/CV_English_Lucas_Camargo_QA.pdf)), HTML, descrição da vaga, pitch, respostas, preparação para entrevista, auditoria heurística de palavras-chave e `fact-check.md`.
- **Armazenamento e memória:** Novos pacotes ficam em `reports/<empresa>/jobs/<ano-mes_slug-da-vaga>/`. O agente atualiza [`applications-tracker.md`](applications-tracker.md); novas respostas só entram em [`questions-bank.md`](questions-bank.md) após validação factual e confirmação do usuário. Os pacotes antigos em `applications/` e `output/` permanecem onde estão.

> **Natureza da automação:** `/company-report` tem extração e geração de relatório implementadas em scripts Python. `/new-opportunity` é um fluxo conduzido pelo agente conforme a skill; a geração do currículo e do `fact-check.md` não é hoje validada por um gerador automatizado próprio.

---

## 🔒 Privacidade e Segurança (.gitignore)

A pasta `reports/` está no [`.gitignore`](.gitignore), mas arquivos como `career-knowledge.md` e os documentos em `memory/` não são excluídos por essa regra. Revise e remova dados pessoais ou confidenciais antes de compartilhar ou publicar o repositório.
