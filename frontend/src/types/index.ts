export interface User {
  id: number;
  email: string;
  full_name: string;
  business_name?: string;
  role: 'admin' | 'manager' | 'viewer';
  is_active: boolean;
  created_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface Product {
  id: number;
  sku: string;
  name: string;
  category?: string;
  brand?: string;
  current_price: number;
  cost_price?: number;
  mrp?: number;
  stock_quantity: number;
  marketplace?: string;
  image_url?: string;
}

export interface ForecastPoint {
  date: string;
  predicted_qty: number;
  lower_bound: number;
  upper_bound: number;
}

export interface ForecastResponse {
  product_id: number;
  product_name: string;
  horizon_days: number;
  model_used: string;
  predictions: ForecastPoint[];
  mape?: number;
  mae?: number;
  accuracy_pct?: number;
}

export interface CompetitorPriceInfo {
  competitor_name: string;
  price: number;
  marketplace: string;
  last_updated?: string;
}

export interface PricingRecommendation {
  product_id: number;
  product_name: string;
  current_price: number;
  cost_price?: number;
  recommended_price: number;
  min_competitor_price: number;
  max_competitor_price: number;
  avg_competitor_price: number;
  competitors: CompetitorPriceInfo[];
  estimated_roi_gain_pct: number;
  elasticity_score: number;
  rationale: string;
}

export interface SimulatorResponse {
  product_id: number;
  current_price: number;
  proposed_price: number;
  current_daily_revenue: number;
  projected_daily_revenue: number;
  current_margin_pct: number;
  projected_margin_pct: number;
  revenue_change_pct: number;
  profit_change_pct: number;
}

export interface SentimentSummary {
  seller_id: number;
  total_reviews: number;
  positive_count: number;
  neutral_count: number;
  negative_count: number;
  positive_pct: number;
  neutral_pct: number;
  negative_pct: number;
  avg_rating: number;
  avg_quality_score: number;
  avg_delivery_score: number;
  avg_packaging_score: number;
  trending_issues: string[];
}

export interface ReviewItem {
  id: number;
  reviewer_name?: string;
  rating?: number;
  title?: string;
  text: string;
  language: string;
  sentiment?: 'positive' | 'neutral' | 'negative';
  sentiment_score?: number;
  aspect_quality?: number;
  aspect_delivery?: number;
  aspect_packaging?: number;
  review_date?: string;
}

export interface CopilotMessage {
  role: 'user' | 'assistant';
  content: string;
  intent?: string;
  charts?: any[];
  recommendations?: string[];
  timestamp: Date;
}

export interface DashboardMetrics {
  total_revenue: number;
  total_orders: number;
  total_products: number;
  avg_rating: number;
  revenue_trend: { date: string; revenue: number; orders: number }[];
  top_products: { id: number; name: string; revenue: number; units_sold: number }[];
  regional_breakdown: { region: string; revenue: number; orders: number }[];
  recent_reviews: {
    product_id: number;
    reviewer: string;
    rating: number;
    text: string;
    sentiment: string;
    date?: string;
  }[];
}

export interface SyncStatus {
  marketplace: string;
  status: string;
  last_sync?: string;
  records_synced: number;
  message: string;
}
