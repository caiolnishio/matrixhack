const WhatsAppScanner = require('./whatsappScanner');
const BlingClient = require('./blingClient');
require('dotenv').config();

/**
 * Aplicação principal que orquestra a varredura do WhatsApp e criação de orçamentos no Bling
 */
async function main() {
  console.log('=================================================');
  console.log('  WhatsApp Scanner + Bling Integration');
  console.log('  Varredura de Pedidos e Criação de Orçamentos');
  console.log('=================================================\n');

  const whatsappScanner = new WhatsAppScanner();
  const blingClient = new BlingClient();

  try {
    // 1. Inicializar WhatsApp
    console.log('📱 Etapa 1: Conectando ao WhatsApp...\n');
    await whatsappScanner.initialize();

    // Aguarda um pouco para garantir que a conexão está estabelecida
    await new Promise(resolve => setTimeout(resolve, 3000));

    // 2. Testar conexão com Bling
    console.log('\n🔗 Etapa 2: Testando conexão com Bling API...\n');
    const blingConnected = await blingClient.testConnection();
    
    if (!blingConnected) {
      console.error('\n⚠️  Não foi possível conectar ao Bling. Verifique suas credenciais no arquivo .env');
      console.log('O scanner continuará, mas não criará orçamentos.\n');
    }

    // 3. Varrer conversas do dia
    console.log('\n📊 Etapa 3: Varrendo conversas do WhatsApp...\n');
    const orders = await whatsappScanner.scanTodayConversations();

    if (orders.length === 0) {
      console.log('ℹ️  Nenhum pedido encontrado nas conversas de hoje.');
      console.log('   Certifique-se de que há mensagens com dados de orçamento/pedido.\n');
    } else {
      // 4. Criar orçamentos no Bling
      console.log(`\n💼 Etapa 4: Criando ${orders.length} orçamento(s) no Bling...\n`);
      
      let successCount = 0;
      let failCount = 0;

      for (let i = 0; i < orders.length; i++) {
        const order = orders[i];
        console.log(`[${i + 1}/${orders.length}] Processando pedido de ${order.clientName}...`);

        try {
          if (blingConnected) {
            // Cria orçamento no Bling
            await blingClient.createQuote(order);
            
            // Envia confirmação para o cliente no WhatsApp
            const confirmationMessage = 
              `✅ Olá ${order.clientName}!\n\n` +
              `Seu orçamento foi criado com sucesso!\n` +
              `Em breve entraremos em contato com mais detalhes.\n\n` +
              `Obrigado!`;
            
            await whatsappScanner.sendConfirmation(order.chatId, confirmationMessage);
            
            successCount++;
          } else {
            console.log('  ⚠️  Pulando criação no Bling (sem conexão)');
            failCount++;
          }
        } catch (error) {
          console.error(`  ✗ Erro ao processar pedido:`, error.message);
          failCount++;
        }

        // Pequeno delay entre requisições para evitar rate limiting
        if (i < orders.length - 1) {
          await new Promise(resolve => setTimeout(resolve, 1000));
        }
      }

      // 5. Relatório final
      console.log('\n=================================================');
      console.log('  RELATÓRIO FINAL');
      console.log('=================================================');
      console.log(`📊 Total de pedidos encontrados: ${orders.length}`);
      console.log(`✓  Orçamentos criados com sucesso: ${successCount}`);
      console.log(`✗  Falhas ao criar orçamentos: ${failCount}`);
      console.log('=================================================\n');

      // Exibe detalhes dos pedidos processados
      if (orders.length > 0) {
        console.log('📋 Detalhes dos pedidos:\n');
        orders.forEach((order, index) => {
          console.log(`${index + 1}. Cliente: ${order.clientName}`);
          console.log(`   Telefone: ${order.clientPhone}`);
          console.log(`   Email: ${order.clientEmail || 'N/A'}`);
          console.log(`   Itens: ${order.items.length}`);
          order.items.forEach((item, idx) => {
            console.log(`     ${idx + 1}) ${item.description} - Qtd: ${item.quantity} - R$ ${item.price.toFixed(2)}`);
          });
          console.log('');
        });
      }
    }

    // Desconectar WhatsApp
    console.log('🔚 Encerrando conexão com WhatsApp...\n');
    await whatsappScanner.disconnect();

    console.log('✓ Processo finalizado com sucesso!\n');
    process.exit(0);

  } catch (error) {
    console.error('\n❌ Erro crítico durante a execução:', error);
    console.error(error.stack);
    
    try {
      await whatsappScanner.disconnect();
    } catch (e) {
      // Ignora erros ao desconectar
    }
    
    process.exit(1);
  }
}

// Tratamento de sinais para encerramento gracioso
process.on('SIGINT', async () => {
  console.log('\n\n⚠️  Processo interrompido pelo usuário');
  process.exit(0);
});

process.on('SIGTERM', async () => {
  console.log('\n\n⚠️  Processo terminado');
  process.exit(0);
});

// Executar aplicação
main();
