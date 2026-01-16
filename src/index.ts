import { BlingClient, Budget } from './bling-client';
import { validateConfig } from './config';

/**
 * Main entry point for Bling integration
 * Demonstrates how to access Bling and create a budget
 */
async function main() {
  try {
    // Validate configuration
    console.log('Validating Bling API configuration...');
    validateConfig();
    console.log('✓ Configuration is valid');

    // Initialize Bling client
    console.log('\nInitializing Bling client...');
    const blingClient = new BlingClient();
    console.log('✓ Bling client initialized');

    // Example: Create a budget
    console.log('\nCreating a budget example...');
    const exampleBudget: Budget = {
      number: '001',
      date: new Date().toISOString().split('T')[0], // Today's date in YYYY-MM-DD format
      customerId: '12345', // Replace with actual customer ID
      items: [
        {
          productId: '98765', // Replace with actual product ID
          quantity: 2,
          unitValue: 50.0,
        },
        {
          productId: '98766', // Replace with actual product ID
          quantity: 1,
          unitValue: 100.0,
        },
      ],
      paymentCondition: '30 dias',
      notes: 'Orçamento criado via API - MatrixHack',
    };

    console.log('Budget data:', JSON.stringify(exampleBudget, null, 2));
    
    // Note: Uncomment the line below to actually create the budget
    // const result = await blingClient.createBudget(exampleBudget);
    // console.log('✓ Budget created successfully:', result);
    
    console.log('\n⚠️  To actually create a budget, uncomment the createBudget call in src/index.ts');
    console.log('⚠️  Make sure to update customer IDs and product IDs with real values from your Bling account');

    // Example: List budgets
    console.log('\nListing budgets is also available...');
    // const budgets = await blingClient.listBudgets();
    // console.log('Budgets:', budgets);

  } catch (error) {
    console.error('\n❌ Error:', error instanceof Error ? error.message : error);
    process.exit(1);
  }
}

// Run main function
if (require.main === module) {
  main();
}

export { BlingClient, Budget };
