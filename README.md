# MatrixHack - Bling ERP Integration

A Node.js/TypeScript application for integrating with Bling ERP API to create and manage budgets (orçamentos/propostas comerciais).

## Features

- ✅ Access Bling ERP API
- ✅ Create budgets (propostas comerciais)
- ✅ List and retrieve budgets
- ✅ TypeScript support for type safety
- ✅ Environment-based configuration

## Prerequisites

- Node.js 16+ installed
- A Bling account with API access
- Bling API credentials (Client ID, Client Secret, Access Token)

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/caiolnishio/matrixhack.git
cd matrixhack
```

### 2. Install dependencies

```bash
npm install
```

### 3. Configure environment variables

Copy the example environment file and add your Bling API credentials:

```bash
cp .env.example .env
```

Edit `.env` and add your Bling credentials:

```env
BLING_CLIENT_ID=your_client_id_here
BLING_CLIENT_SECRET=your_client_secret_here
BLING_ACCESS_TOKEN=your_access_token_here
```

**How to get Bling API credentials:**
1. Access [Bling Developer Portal](https://developer.bling.com.br/)
2. Create an application to get your Client ID and Client Secret
3. Follow the OAuth 2.0 flow to obtain an Access Token
4. See [Bling API Authentication Guide](https://developer.bling.com.br/bling-api)

### 4. Build the project

```bash
npm run build
```

### 5. Run the application

```bash
npm start
```

Or run in development mode:

```bash
npm run dev
```

## Usage

### Creating a Budget

```typescript
import { BlingClient, Budget } from './bling-client';

const blingClient = new BlingClient();

const budget: Budget = {
  number: '001',
  date: '2026-01-16',
  customerId: '12345', // Your customer ID from Bling
  items: [
    {
      productId: '98765', // Your product ID from Bling
      quantity: 2,
      unitValue: 50.0,
    },
  ],
  paymentCondition: '30 dias',
  notes: 'Budget created via API',
};

const result = await blingClient.createBudget(budget);
console.log('Budget created:', result);
```

### Listing Budgets

```typescript
const budgets = await blingClient.listBudgets();
console.log('All budgets:', budgets);
```

### Getting a Specific Budget

```typescript
const budget = await blingClient.getBudget('budget-id');
console.log('Budget details:', budget);
```

## API Reference

### BlingClient

The main client for interacting with Bling API.

#### Methods

- `createBudget(budget: Budget): Promise<any>` - Create a new budget
- `listBudgets(params?: any): Promise<any>` - List all budgets
- `getBudget(id: string): Promise<any>` - Get a specific budget by ID

### Budget Interface

```typescript
interface Budget {
  number?: string;           // Budget number
  date: string;              // Date in YYYY-MM-DD format
  customerId: string;        // Bling customer ID
  items: BudgetItem[];       // List of items
  paymentCondition?: string; // Payment terms
  notes?: string;            // Additional notes
}

interface BudgetItem {
  productId: string;  // Bling product ID
  quantity: number;   // Quantity
  unitValue: number;  // Unit price
}
```

## Project Structure

```
matrixhack/
├── src/
│   ├── index.ts          # Main entry point with examples
│   ├── bling-client.ts   # Bling API client wrapper
│   └── config.ts         # Configuration management
├── dist/                 # Compiled JavaScript (generated)
├── .env.example          # Example environment variables
├── .gitignore           # Git ignore rules
├── package.json         # Project dependencies
├── tsconfig.json        # TypeScript configuration
└── README.md            # This file
```

## Resources

- [Bling API Documentation](https://developer.bling.com.br/referencia)
- [Bling API Authentication](https://developer.bling.com.br/bling-api)
- [bling-erp-api Library](https://github.com/AlexandreBellas/bling-erp-api-js)

## License

Apache-2.0 - See [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues related to:
- This integration: Open an issue in this repository
- Bling API: Contact [Bling Support](https://www.bling.com.br/api-bling)