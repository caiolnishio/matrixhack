/**
 * Extrai dados de cadastro e orçamento de mensagens do WhatsApp
 */
class MessageParser {
  /**
   * Verifica se a mensagem contém dados de cadastro/orçamento
   * @param {string} message - Mensagem a ser analisada
   * @returns {boolean}
   */
  static hasOrderData(message) {
    if (!message) return false;
    
    const lowerMessage = message.toLowerCase();
    
    // Palavras-chave que indicam dados de pedido/orçamento
    const keywords = [
      'orçamento',
      'orcamento',
      'pedido',
      'comprar',
      'cotação',
      'cotacao',
      'preço',
      'preco',
      'valor',
      'quantidade'
    ];
    
    // Verifica se contém pelo menos uma palavra-chave
    const hasKeyword = keywords.some(keyword => lowerMessage.includes(keyword));
    
    // Verifica se parece conter informações de produto (números + texto)
    const hasProductInfo = /\d+/.test(message) && message.length > 20;
    
    return hasKeyword && hasProductInfo;
  }

  /**
   * Extrai dados estruturados de uma mensagem
   * @param {string} message - Mensagem do WhatsApp
   * @param {string} contactName - Nome do contato
   * @param {string} contactPhone - Telefone do contato
   * @returns {Object|null} Dados extraídos ou null se não encontrar
   */
  static extractOrderData(message, contactName, contactPhone) {
    if (!this.hasOrderData(message)) {
      return null;
    }

    // Tenta extrair email
    const emailRegex = /([a-zA-Z0-9._-]+@[a-zA-Z0-9._-]+\.[a-zA-Z0-9._-]+)/;
    const emailMatch = message.match(emailRegex);
    const email = emailMatch ? emailMatch[1] : '';

    // Tenta extrair itens (formato flexível)
    const items = this.extractItems(message);

    if (items.length === 0) {
      // Se não conseguiu extrair itens estruturados, cria um item genérico
      items.push({
        description: message.substring(0, 100).trim(),
        quantity: 1,
        price: 0
      });
    }

    return {
      clientName: contactName,
      clientPhone: contactPhone,
      clientEmail: email,
      items: items,
      originalMessage: message
    };
  }

  /**
   * Extrai itens da mensagem
   * @param {string} message - Mensagem do WhatsApp
   * @returns {Array} Lista de itens
   */
  static extractItems(message) {
    const items = [];

    // Padrão 1: "Produto X - Qtd: Y - R$ Z"
    const pattern1 = /(.+?)\s*[-–]\s*(?:qtd|quantidade|quant)[\s:]*(\d+)\s*[-–]\s*(?:R\$|r\$|rs|reais?)?\s*(\d+(?:[.,]\d+)?)/gi;
    let match;
    
    while ((match = pattern1.exec(message)) !== null) {
      items.push({
        description: match[1].trim(),
        quantity: parseInt(match[2]),
        price: parseFloat(match[3].replace(',', '.'))
      });
    }

    // Padrão 2: "X unidades de Y por R$ Z"
    const pattern2 = /(\d+)\s*(?:unidades?|un|pcs?|peças?)\s+(?:de|do)\s+(.+?)\s+(?:por|valor|preço|preco)?\s*(?:R\$|r\$|rs)?\s*(\d+(?:[.,]\d+)?)/gi;
    
    while ((match = pattern2.exec(message)) !== null) {
      items.push({
        description: match[2].trim(),
        quantity: parseInt(match[1]),
        price: parseFloat(match[3].replace(',', '.'))
      });
    }

    // Padrão 3: Linhas com formato livre (produto - quantidade - preço)
    const lines = message.split('\n');
    for (const line of lines) {
      const numbersInLine = line.match(/\d+(?:[.,]\d+)?/g);
      if (numbersInLine && numbersInLine.length >= 2 && line.length > 10) {
        // Tenta identificar quantidade e preço
        // Quantidade geralmente é um número inteiro pequeno (< 1000)
        // Preço geralmente tem decimais ou é maior
        const nums = numbersInLine.map(n => parseFloat(n.replace(',', '.')));
        
        // Separa números que parecem quantidades (inteiros pequenos) dos que parecem preços
        const likelyQuantities = nums.filter(n => n < 1000 && n === Math.floor(n));
        const likelyPrices = nums.filter(n => n >= 10 || n !== Math.floor(n));
        
        // Se não encontrou valores que parecem quantidade ou preço, usa heurística simples
        let quantity = 1;
        let price = 0;
        
        if (likelyQuantities.length > 0 && likelyPrices.length > 0) {
          // Caso ideal: temos ambos quantidade e preço
          quantity = Math.min(...likelyQuantities);
          price = Math.max(...likelyPrices);
        } else if (nums.length === 2) {
          // Dois números: assume que o menor é quantidade e o maior é preço
          quantity = Math.min(...nums);
          price = Math.max(...nums);
          // Se o "menor" for maior que 100, provavelmente não é quantidade
          if (quantity > 100) {
            quantity = 1;
            price = Math.max(...nums);
          }
        } else {
          // Múltiplos números sem padrão claro: usa o maior como preço
          price = Math.max(...nums);
          const possibleQty = Math.min(...nums);
          quantity = possibleQty < 1000 ? possibleQty : 1;
        }
        
        // Remove números da descrição
        const description = line.replace(/\d+(?:[.,]\d+)?/g, '').replace(/[-–:]/g, ' ').trim();
        
        if (description.length > 3 && !items.some(item => item.description === description)) {
          items.push({
            description: description.substring(0, 100),
            quantity: Math.max(1, Math.floor(quantity)),
            price: price
          });
        }
      }
    }

    return items;
  }
}

module.exports = MessageParser;
