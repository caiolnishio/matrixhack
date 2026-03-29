import Bling from 'bling-erp-api';
import { CONFIG } from './config';

/**
 * Interface for budget item
 */
export interface BudgetItem {
  productId: string;
  quantity: number;
  unitValue: number;
}

/**
 * Interface for budget creation
 */
export interface Budget {
  number?: string;
  date: string;
  customerId: string;
  items: BudgetItem[];
  paymentCondition?: string;
  notes?: string;
}

/**
 * Bling API response wrapper
 */
export interface BlingResponse<T> {
  data?: T;
  errors?: any[];
}

/**
 * Budget response from Bling API
 */
export interface BudgetResponse {
  id?: string;
  numero?: string;
  data?: string;
  cliente?: {
    id: string;
    nome?: string;
  };
  itens?: any[];
  condicaoPagamento?: string;
  observacoes?: string;
  total?: number;
}

/**
 * Bling Client wrapper for budget operations
 */
export class BlingClient {
  private client: any; // The bling-erp-api library doesn't export types

  constructor() {
    this.client = new Bling(CONFIG.bling.accessToken);
  }

  /**
   * Create a budget (proposta comercial) in Bling
   * @param budget Budget data
   * @returns Created budget response
   */
  async createBudget(budget: Budget): Promise<BlingResponse<BudgetResponse>> {
    try {
      const payload = {
        numero: budget.number,
        data: budget.date,
        cliente: {
          id: budget.customerId,
        },
        itens: budget.items.map((item) => ({
          produto: { id: item.productId },
          quantidade: item.quantity,
          valorUnitario: item.unitValue,
        })),
        condicaoPagamento: budget.paymentCondition,
        observacoes: budget.notes,
      };

      const response = await this.client.propostasComerciais.create(payload);
      return response;
    } catch (error) {
      console.error('Error creating budget in Bling:', error);
      throw error;
    }
  }

  /**
   * List budgets (propostas comerciais) from Bling
   * @param params Optional query parameters
   * @returns List of budgets
   */
  async listBudgets(params?: any): Promise<BlingResponse<BudgetResponse[]>> {
    try {
      const response = await this.client.propostasComerciais.get(params);
      return response;
    } catch (error) {
      console.error('Error listing budgets from Bling:', error);
      throw error;
    }
  }

  /**
   * Get a specific budget by ID
   * @param id Budget ID
   * @returns Budget details
   */
  async getBudget(id: string): Promise<BlingResponse<BudgetResponse>> {
    try {
      const response = await this.client.propostasComerciais.getById(id);
      return response;
    } catch (error) {
      console.error('Error getting budget from Bling:', error);
      throw error;
    }
  }
}
