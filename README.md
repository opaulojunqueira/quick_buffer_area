# Buffer Rápido + Área 📏🟦

**Buffer Rápido + Área** é um complemento para o **QGIS** projetado para agilizar o fluxo de trabalho de criação de buffers, automatizando o cálculo de área (m² e hectares) e oferecendo uma interface moderna e intuitiva.

---

## ✨ Principais Funcionalidades

- **Criação de Buffer em Metros**: Delimitação rápida baseada em distância fixa.
- **Cálculo de Área Automático**: Três novos campos são adicionados automaticamente à camada de saída:
  - `dist_buf`: A distância utilizada para o buffer.
  - `area_m2`: Área total calculada em metros quadrados.
  - `area_ha`: Área convertida para hectares.
- **Interface Moderna e Colapsável**:
  - Painel **Avançado** colapsável (dropdown estilo native QGIS).
  - Controle preciso de contorno e preenchimento.
  - Alinhamento visual e ícones intuitivos.
- **Estilização Inteligente**:
  - Aplica o estilo customizado (cor/opacidade) apenas quando solicitado.
  - Estilo padrão discreto (apenas contorno) quando as opções avançadas não são alteradas.

## 🚀 Como Usar

1. **Selecione a Camada**: Escolha a camada vetorial ativa no QGIS.
2. **Defina a Distância**: Insira o valor do buffer em metros no campo "Distância (m)".
3. **Personalize (Opcional)**: Abra o menu **Avançado** para alterar cores, espessura de contorno e opacidade de preenchimento.
4. **Executar**: Clique em **OK**. Uma nova camada temporária (Memory Layer) será criada com o buffer e as informações de área calculadas.

## 🛠️ Instalação

### Via GitHub (Manual)
1. Baixe este repositório como ZIP.
2. No QGIS, vá em `Complementos` > `Gerenciar e Instalar Complementos`.
3. Selecione `Instalar a partir do ZIP` e selecione o arquivo baixado.

## 📄 Licença

Este projeto é licenciado sob a **GNU GPL v2+**.

---
**Autor:** Paulo Junqueira  
**Site:** [paulojunqueira.com](https://paulojunqueira.com)  
**Repositório:** [github.com/opaulojunqueira/quick_buffer_area](https://github.com/opaulojunqueira/quick_buffer_area)
