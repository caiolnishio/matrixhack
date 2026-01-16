import { config } from 'dotenv';

// Load environment variables
config();

export const CONFIG = {
  bling: {
    clientId: process.env.BLING_CLIENT_ID || '',
    clientSecret: process.env.BLING_CLIENT_SECRET || '',
    accessToken: process.env.BLING_ACCESS_TOKEN || '',
  },
};

// Validate required configuration
export function validateConfig(): void {
  const { clientId, clientSecret, accessToken } = CONFIG.bling;
  
  if (!clientId || !clientSecret || !accessToken) {
    throw new Error(
      'Missing Bling API credentials. Please check your .env file and ensure BLING_CLIENT_ID, BLING_CLIENT_SECRET, and BLING_ACCESS_TOKEN are set.'
    );
  }
}
