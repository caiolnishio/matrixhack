const axios = require('axios');
require('dotenv').config();

/**
 * Cliente para integração com a API do Bling
 */
class BlingClient {
  constructor() {
    this.apiKey = process.env.BLING_API_KEY;
    this.apiUrl = process.env.BLING_API_URL || 'https://bling.com.br/Api/v3';
    
    if (!this.apiKey) {
      throw new Error('BLING_API_KEY não configurada no arquivo .env');
    }

    this.client = axios.create({
      baseURL: this.apiUrl,
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      }
    });
  }

  /**
   * Cria um orçamento no Bling
   * @param {Object} orderData - Dados do pedido
   * @param {string} orderData.clientName - Nome do cliente
   * @param {string} orderData.clientPhone - Telefone do cliente
   * @param {string} orderData.clientEmail - Email do cliente (opcional)
   * @param {Array} orderData.items - Lista de itens do pedido
   * @param {string} orderData.items[].description - Descrição do item
   * @param {number} orderData.items[].quantity - Quantidade
   * @param {number} orderData.items[].price - Preço unitário
   * @returns {Promise<Object>} Resposta da API do Bling
   */
  async createQuote(orderData) {
    try {
      // Formata os dados para o padrão da API do Bling
      const blingData = {
        contato: {
          nome: orderData.clientName,
          numeroDocumento: orderData.clientPhone,
          telefone: orderData.clientPhone,
          email: orderData.clientEmail || ''
        },
        itens: orderData.items.map(item => ({
          descricao: item.description,
          quantidade: item.quantity,
          valor: item.price
        })),
        observacoes: `Pedido capturado via WhatsApp em ${new Date().toLocaleDateString('pt-BR')}`
      };

      const response = await this.client.post('/pedidos/orcamentos', blingData);
      
      console.log(`✓ Orçamento criado com sucesso para ${orderData.clientName}`);
      return response.data;
    } catch (error) {
      console.error(`✗ Erro ao criar orçamento para ${orderData.clientName}:`, error.message);
      if (error.response) {
        console.error('Detalhes do erro:', error.response.data);
      }
      throw error;
    }
  }

  /**
   * Testa a conexão com a API do Bling
   */
  async testConnection() {
    try {
      await this.client.get('/situacoes/modulos');
      console.log('✓ Conexão com Bling API estabelecida com sucesso');
      return true;
    } catch (error) {
      console.error('✗ Erro ao conectar com Bling API:', error.message);
      return false;
    }
  }
}

module.exports = BlingClient;
