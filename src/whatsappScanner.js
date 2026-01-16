const { Client, LocalAuth } = require('whatsapp-web.js');
const qrcode = require('qrcode-terminal');
const MessageParser = require('./messageParser');

/**
 * Scanner de conversas do WhatsApp
 */
class WhatsAppScanner {
  constructor() {
    this.client = new Client({
      authStrategy: new LocalAuth(),
      puppeteer: {
        headless: true,
        args: ['--no-sandbox', '--disable-setuid-sandbox']
      }
    });

    this.setupEventHandlers();
  }

  /**
   * Configura os handlers de eventos do cliente WhatsApp
   */
  setupEventHandlers() {
    this.client.on('qr', (qr) => {
      console.log('\n📱 Escaneie o QR Code abaixo com seu WhatsApp:\n');
      qrcode.generate(qr, { small: true });
    });

    this.client.on('ready', () => {
      console.log('✓ WhatsApp conectado com sucesso!');
    });

    this.client.on('authenticated', () => {
      console.log('✓ Autenticado no WhatsApp');
    });

    this.client.on('auth_failure', (msg) => {
      console.error('✗ Falha na autenticação:', msg);
    });

    this.client.on('disconnected', (reason) => {
      console.log('✗ WhatsApp desconectado:', reason);
    });
  }

  /**
   * Inicializa a conexão com o WhatsApp
   */
  async initialize() {
    console.log('Iniciando cliente WhatsApp...');
    await this.client.initialize();
  }

  /**
   * Varre as conversas do dia atual buscando dados de pedidos
   * @returns {Promise<Array>} Lista de pedidos encontrados
   */
  async scanTodayConversations() {
    console.log('\n🔍 Iniciando varredura das conversas de hoje...\n');

    const orders = [];
    const chats = await this.client.getChats();
    
    // Data de hoje (início e fim do dia)
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const todayStart = Math.floor(today.getTime() / 1000);
    
    const tomorrow = new Date(today);
    tomorrow.setDate(tomorrow.getDate() + 1);
    const todayEnd = Math.floor(tomorrow.getTime() / 1000);

    console.log(`📅 Buscando conversas de ${today.toLocaleDateString('pt-BR')}\n`);

    for (const chat of chats) {
      try {
        // Busca mensagens do dia
        const messages = await chat.fetchMessages({ limit: 100 });
        
        const todayMessages = messages.filter(msg => {
          return msg.timestamp >= todayStart && msg.timestamp < todayEnd;
        });

        if (todayMessages.length === 0) continue;

        // Pega informações do contato
        const contact = await chat.getContact();
        const contactName = contact.pushname || contact.name || chat.name;
        const contactPhone = contact.number || chat.id.user;

        console.log(`  Analisando conversa com: ${contactName}`);

        // Analisa cada mensagem do dia
        for (const msg of todayMessages) {
          if (!msg.fromMe && msg.body) {
            const orderData = MessageParser.extractOrderData(
              msg.body,
              contactName,
              contactPhone
            );

            if (orderData) {
              console.log(`    ✓ Dados de pedido encontrados!`);
              orders.push({
                ...orderData,
                chatId: chat.id._serialized,
                messageTimestamp: msg.timestamp
              });
            }
          }
        }
      } catch (error) {
        console.error(`  ✗ Erro ao processar chat ${chat.name}:`, error.message);
      }
    }

    console.log(`\n📊 Varredura concluída: ${orders.length} pedido(s) encontrado(s)\n`);
    return orders;
  }

  /**
   * Envia uma mensagem de confirmação para o cliente
   * @param {string} chatId - ID do chat
   * @param {string} message - Mensagem a ser enviada
   */
  async sendConfirmation(chatId, message) {
    try {
      await this.client.sendMessage(chatId, message);
      console.log(`  ✓ Mensagem de confirmação enviada`);
    } catch (error) {
      console.error(`  ✗ Erro ao enviar mensagem de confirmação:`, error.message);
    }
  }

  /**
   * Encerra a conexão com o WhatsApp
   */
  async disconnect() {
    await this.client.destroy();
    console.log('WhatsApp desconectado');
  }
}

module.exports = WhatsAppScanner;
