import { useState, useEffect } from 'react';
import { pricingApi, dashboardApi } from '../../services/api';
import { Product, PricingRecommendation, SimulatorResponse } from '../../types';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell,
} from 'recharts';
import { DollarSign, RefreshCw, Zap, TrendingUp, ArrowRight } from 'lucide-react';
import clsx from 'clsx';

export default function PricingPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedProduct, setSelectedProduct] = useState<number | null>(null);
  const [recommendation, setRecommendation] = useState<PricingRecommendation | null>(null);
  const [simulatorResult, setSimulatorResult] = useState<SimulatorResponse | null>(null);
  const [proposedPrice, setProposedPrice] = useState('');
  const [loading, setLoading] = useState(false);
  const [simLoading, setSimLoading] = useState(false);

  useEffect(() => {
    dashboardApi.getProducts().then((res) => {
      setProducts(res.data);
      if (res.data.length > 0) setSelectedProduct(res.data[0].id);
    });
  }, []);

  const fetchRecommendation = async () => {
    if (!selectedProduct) return;
    setLoading(true);
    try {
      const res = await pricingApi.getRecommendation(selectedProduct);
      setRecommendation(res.data);
      setProposedPrice(res.data.recommended_price.toString());
      setSimulatorResult(null);
    } catch {
      alert('Failed to fetch pricing recommendation');
    } finally {
      setLoading(false);
    }
  };

  const runSimulator = async () => {
    if (!selectedProduct || !proposedPrice) return;
    setSimLoading(true);
    try {
      const res = await pricingApi.simulate(selectedProduct, parseFloat(proposedPrice));
      setSimulatorResult(res.data);
    } catch {
      alert('Simulation failed');
    } finally {
      setSimLoading(false);
    }
  };

  const compChartData = recommendation?.competitors.map((c) => ({
    name: c.competitor_name,
    price: c.price,
  })) || [];

  if (recommendation) {
    compChartData.push({
      name: 'Your Price',
      price: recommendation.current_price,
    });
    compChartData.push({
      name: 'AI Recommended',
      price: recommendation.recommended_price,
    });
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Pricing Intelligence</h1>
        <p className="text-sm text-gray-500">AI-powered pricing recommendations & what-if profit simulator</p>
      </div>

      {/* Controls */}
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <div className="flex flex-col sm:flex-row gap-4 items-end">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-700 mb-1">Product</label>
            <select
              value={selectedProduct || ''}
              onChange={(e) => setSelectedProduct(Number(e.target.value))}
              className="w-full px-3 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
            >
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} — ₹{p.current_price}
                </option>
              ))}
            </select>
          </div>
          <button
            onClick={fetchRecommendation}
            disabled={loading}
            className="flex items-center gap-2 px-6 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <DollarSign className="w-4 h-4" />}
            {loading ? 'Analyzing...' : 'Get Recommendation'}
          </button>
        </div>
      </div>

      {recommendation && (
        <>
          {/* Pricing Summary Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <span className="text-sm text-gray-500">Your Price</span>
              <p className="text-2xl font-bold text-gray-900 mt-1">₹{recommendation.current_price.toLocaleString('en-IN')}</p>
            </div>
            <div className="bg-white rounded-xl border-2 border-green-500 p-5 relative">
              <span className="absolute -top-2.5 left-3 bg-green-500 text-white text-xs px-2 py-0.5 rounded-full">AI RECOMMENDED</span>
              <span className="text-sm text-gray-500">Optimal Price</span>
              <p className="text-2xl font-bold text-green-600 mt-1">₹{recommendation.recommended_price.toLocaleString('en-IN')}</p>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <span className="text-sm text-gray-500">ROI Impact</span>
              <p className={clsx('text-2xl font-bold mt-1', recommendation.estimated_roi_gain_pct >= 0 ? 'text-green-600' : 'text-red-600')}>
                {recommendation.estimated_roi_gain_pct >= 0 ? '+' : ''}{recommendation.estimated_roi_gain_pct}%
              </p>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <span className="text-sm text-gray-500">Avg Competitor</span>
              <p className="text-2xl font-bold text-gray-900 mt-1">₹{recommendation.avg_competitor_price.toLocaleString('en-IN')}</p>
            </div>
          </div>

          {/* Competitor Chart */}
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Price Comparison</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={compChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tickFormatter={(v) => `₹${v}`} tick={{ fontSize: 11 }} />
                <Tooltip formatter={(v: number) => [`₹${v.toLocaleString('en-IN')}`, 'Price']} />
                <Bar dataKey="price" radius={[4, 4, 0, 0]}>
                  {compChartData.map((entry, i) => (
                    <Cell
                      key={i}
                      fill={
                        entry.name === 'AI Recommended' ? '#10b981' :
                        entry.name === 'Your Price' ? '#f97316' : '#94a3b8'
                      }
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <p className="text-sm text-gray-600 mt-4 p-3 bg-blue-50 rounded-lg">
              💡 {recommendation.rationale}
            </p>
          </div>

          {/* What-If Simulator */}
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <h2 className="text-lg font-semibold text-gray-900 mb-1">
              <Zap className="w-5 h-5 inline mr-1 text-yellow-500" />
              What-If Profit Simulator
            </h2>
            <p className="text-sm text-gray-500 mb-4">Adjust the price and see projected revenue & margin impact</p>

            <div className="flex flex-col sm:flex-row gap-4 items-end mb-6">
              <div className="flex-1">
                <label className="block text-sm font-medium text-gray-700 mb-1">Proposed Price (₹)</label>
                <input
                  type="number"
                  value={proposedPrice}
                  onChange={(e) => setProposedPrice(e.target.value)}
                  className="w-full px-4 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
                  min={0}
                  step={10}
                />
              </div>
              <button
                onClick={runSimulator}
                disabled={simLoading}
                className="flex items-center gap-2 px-6 py-2.5 bg-purple-600 text-white font-medium rounded-lg hover:bg-purple-700 disabled:opacity-50"
              >
                {simLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Zap className="w-4 h-4" />}
                Simulate
              </button>
            </div>

            {simulatorResult && (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <div className="p-4 bg-gray-50 rounded-lg">
                  <span className="text-xs text-gray-500">Daily Revenue</span>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="text-sm text-gray-500">₹{simulatorResult.current_daily_revenue.toFixed(0)}</span>
                    <ArrowRight className="w-4 h-4 text-gray-400" />
                    <span className="text-lg font-bold text-gray-900">₹{simulatorResult.projected_daily_revenue.toFixed(0)}</span>
                  </div>
                  <span className={clsx('text-xs font-medium', simulatorResult.revenue_change_pct >= 0 ? 'text-green-600' : 'text-red-600')}>
                    {simulatorResult.revenue_change_pct >= 0 ? '+' : ''}{simulatorResult.revenue_change_pct.toFixed(1)}%
                  </span>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <span className="text-xs text-gray-500">Margin</span>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="text-sm text-gray-500">{simulatorResult.current_margin_pct.toFixed(1)}%</span>
                    <ArrowRight className="w-4 h-4 text-gray-400" />
                    <span className="text-lg font-bold text-gray-900">{simulatorResult.projected_margin_pct.toFixed(1)}%</span>
                  </div>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <span className="text-xs text-gray-500">Profit Impact</span>
                  <p className={clsx('text-xl font-bold mt-1', simulatorResult.profit_change_pct >= 0 ? 'text-green-600' : 'text-red-600')}>
                    {simulatorResult.profit_change_pct >= 0 ? '+' : ''}{simulatorResult.profit_change_pct.toFixed(1)}%
                  </p>
                </div>
                <div className="p-4 bg-gray-50 rounded-lg">
                  <span className="text-xs text-gray-500">Price Change</span>
                  <p className="text-xl font-bold mt-1 text-gray-900">
                    ₹{simulatorResult.current_price} → ₹{simulatorResult.proposed_price}
                  </p>
                </div>
              </div>
            )}
          </div>
        </>
      )}

      {!recommendation && !loading && (
        <div className="bg-white rounded-xl border border-gray-200 p-12 text-center">
          <DollarSign className="w-12 h-12 text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500">Select a product and click "Get Recommendation" for AI pricing insights</p>
        </div>
      )}
    </div>
  );
}
