# MatrixHack - WhatsApp Scanner + Bling Integration

Sistema automatizado de varredura de conversas do WhatsApp para capturar dados de pedidos e criar orçamentos automaticamente no Bling ERP.

## 📋 Funcionalidades

- ✅ Conexão automática com WhatsApp via QR Code
- 🔍 Varredura inteligente de conversas do dia atual
- 📊 Extração automática de dados de pedidos (nome, telefone, produtos, quantidades, preços)
- 💼 Criação automática de orçamentos no Bling ERP
- 📱 Envio de confirmação automática para clientes via WhatsApp
- 📈 Relatório detalhado do processamento

## 🚀 Instalação

### Pré-requisitos

- Node.js 14.x ou superior
- Conta no Bling com acesso à API
- WhatsApp ativo em um dispositivo móvel

### Passos

1. Clone o repositório:
```bash
git clone https://github.com/caiolnishio/matrixhack.git
cd matrixhack
```

2. Instale as dependências:
```bash
npm install
```

3. Configure as variáveis de ambiente:
```bash
cp .env.example .env
```

Edite o arquivo `.env` e adicione sua chave de API do Bling:
```
BLING_API_KEY=sua_chave_api_aqui
BLING_API_URL=https://bling.com.br/Api/v3
```

## 🎯 Como Usar

### Executar a Varredura

Execute o comando:
```bash
npm start
```

### Primeira Execução

1. Um QR Code será exibido no terminal
2. Abra o WhatsApp no seu celular
3. Vá em **Configurações** > **WhatsApp Web**
4. Escaneie o QR Code
5. O sistema começará a varredura automaticamente

### Execução em Modo de Desenvolvimento

Para desenvolvimento com auto-reload:
```bash
npm run dev
```

## 📝 Como o Sistema Identifica Pedidos

O sistema analisa mensagens recebidas hoje e busca por:

### Palavras-chave
- Orçamento, pedido, comprar
- Cotação, preço, valor
- Quantidade

### Padrões de Dados Reconhecidos

**Formato 1:** Produto - Qtd: X - R$ Y
```
Notebook Dell - Qtd: 2 - R$ 3500,00
```

**Formato 2:** X unidades de Y por R$ Z
```
5 unidades de Mouse Logitech por R$ 150
```

**Formato 3:** Linhas com produto, quantidade e preço
```
Teclado Mecânico
Quantidade: 3
Valor: R$ 450,00
```

### Dados Extraídos

- Nome do cliente (nome do contato no WhatsApp)
- Telefone (número do WhatsApp)
- Email (se mencionado na mensagem)
- Lista de produtos com quantidades e preços

## 🔧 Estrutura do Projeto

```
matrixhack/
├── src/
│   ├── index.js           # Aplicação principal
│   ├── whatsappScanner.js # Scanner de conversas do WhatsApp
│   ├── messageParser.js   # Parser de mensagens
│   └── blingClient.js     # Cliente da API do Bling
├── .env.example           # Exemplo de configuração
├── .gitignore            # Arquivos ignorados pelo Git
├── package.json          # Dependências e scripts
└── README.md            # Este arquivo
```

## 🔐 Segurança

- ⚠️ **NUNCA** commite o arquivo `.env` com suas credenciais
- As credenciais do WhatsApp são armazenadas localmente em `.wwebjs_auth/`
- A API do Bling usa autenticação Bearer Token

## 🛠️ Tecnologias Utilizadas

- **Node.js** - Runtime JavaScript
- **whatsapp-web.js** - Biblioteca para integração com WhatsApp Web
- **axios** - Cliente HTTP para requisições à API do Bling
- **qrcode-terminal** - Exibição de QR Code no terminal
- **dotenv** - Gerenciamento de variáveis de ambiente

## 📊 Exemplo de Saída

```
=================================================
  WhatsApp Scanner + Bling Integration
  Varredura de Pedidos e Criação de Orçamentos
=================================================

📱 Etapa 1: Conectando ao WhatsApp...
✓ WhatsApp conectado com sucesso!

🔗 Etapa 2: Testando conexão com Bling API...
✓ Conexão com Bling API estabelecida com sucesso

📊 Etapa 3: Varrendo conversas do WhatsApp...
📅 Buscando conversas de 16/01/2026

  Analisando conversa com: João Silva
    ✓ Dados de pedido encontrados!
  Analisando conversa com: Maria Santos
    ✓ Dados de pedido encontrados!

📊 Varredura concluída: 2 pedido(s) encontrado(s)

💼 Etapa 4: Criando 2 orçamento(s) no Bling...

[1/2] Processando pedido de João Silva...
✓ Orçamento criado com sucesso para João Silva
  ✓ Mensagem de confirmação enviada

[2/2] Processando pedido de Maria Santos...
✓ Orçamento criado com sucesso para Maria Santos
  ✓ Mensagem de confirmação enviada

=================================================
  RELATÓRIO FINAL
=================================================
📊 Total de pedidos encontrados: 2
✓  Orçamentos criados com sucesso: 2
✗  Falhas ao criar orçamentos: 0
=================================================
```

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

## ⚠️ Avisos

- Este projeto é uma ferramenta de automação e deve ser usado de acordo com os Termos de Serviço do WhatsApp
- Certifique-se de ter permissão dos seus clientes antes de processar suas mensagens
- O uso da API do Bling está sujeito aos termos e limites da plataforma

## 📞 Suporte

Para problemas ou dúvidas, abra uma issue no GitHub.