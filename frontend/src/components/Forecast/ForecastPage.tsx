import { useState, useEffect } from 'react';
import { forecastApi, dashboardApi } from '../../services/api';
import { Product, ForecastResponse } from '../../types';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer,
  Legend,
} from 'recharts';
import { TrendingUp, RefreshCw, Target, BarChart3 } from 'lucide-react';
import clsx from 'clsx';

export default function ForecastPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [selectedProduct, setSelectedProduct] = useState<number | null>(null);
  const [horizon, setHorizon] = useState(30);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [productsLoading, setProductsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    dashboardApi.getProducts().then((res) => {
      setProducts(res.data);
      if (res.data.length > 0) setSelectedProduct(res.data[0].id);
    }).finally(() => setProductsLoading(false));
  }, []);

  const runForecast = async () => {
    if (!selectedProduct) return;
    setLoading(true);
    setError('');
    try {
      const res = await forecastApi.getForecast(selectedProduct, horizon);
      setForecast(res.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Forecast failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Demand Forecasting</h1>
        <p className="text-sm text-gray-500">AI-powered 30/60/90-day sales predictions with confidence intervals</p>
      </div>

      {/* Controls */}
      <div className="bg-white rounded-xl border border-gray-200 p-5">
        <div className="flex flex-col sm:flex-row gap-4 items-end">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-700 mb-1">Product</label>
            <select
              value={selectedProduct || ''}
              onChange={(e) => setSelectedProduct(Number(e.target.value))}
              className="w-full px-3 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500 focus:border-orange-500"
              disabled={productsLoading}
            >
              {productsLoading && <option>Loading products...</option>}
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name} ({p.sku})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Forecast Horizon</label>
            <div className="flex gap-2">
              {[30, 60, 90].map((h) => (
                <button
                  key={h}
                  onClick={() => setHorizon(h)}
                  className={clsx(
                    'px-4 py-2.5 text-sm font-medium rounded-lg border transition-colors',
                    horizon === h
                      ? 'bg-orange-500 text-white border-orange-500'
                      : 'border-gray-300 text-gray-700 hover:bg-gray-50'
                  )}
                >
                  {h} Days
                </button>
              ))}
            </div>
          </div>

          <button
            onClick={runForecast}
            disabled={loading || !selectedProduct}
            className="flex items-center gap-2 px-6 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
          >
            {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <TrendingUp className="w-4 h-4" />}
            {loading ? 'Running...' : 'Run Forecast'}
          </button>
        </div>
      </div>

      {error && (
        <div className="p-4 bg-red-50 border border-red-200 text-red-700 rounded-xl">{error}</div>
      )}

      {/* Results */}
      {forecast && (
        <>
          {/* Accuracy Metrics */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <div className="flex items-center gap-2 mb-2">
                <Target className="w-5 h-5 text-green-600" />
                <span className="text-sm font-medium text-gray-500">Accuracy</span>
              </div>
              <p className="text-2xl font-bold text-green-600">{forecast.accuracy_pct?.toFixed(1)}%</p>
              <p className="text-xs text-gray-400 mt-1">MAPE: {forecast.mape?.toFixed(2)}%</p>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <div className="flex items-center gap-2 mb-2">
                <BarChart3 className="w-5 h-5 text-blue-600" />
                <span className="text-sm font-medium text-gray-500">Model Used</span>
              </div>
              <p className="text-lg font-bold text-blue-600 capitalize">{forecast.model_used.replace('_', ' ')}</p>
              <p className="text-xs text-gray-400 mt-1">MAE: {forecast.mae?.toFixed(2)} units</p>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <div className="flex items-center gap-2 mb-2">
                <TrendingUp className="w-5 h-5 text-orange-600" />
                <span className="text-sm font-medium text-gray-500">Total Predicted</span>
              </div>
              <p className="text-2xl font-bold text-orange-600">
                {forecast.predictions.reduce((sum, p) => sum + p.predicted_qty, 0).toFixed(0)} units
              </p>
              <p className="text-xs text-gray-400 mt-1">{forecast.horizon_days} day horizon</p>
            </div>
          </div>

          {/* Forecast Chart */}
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <h2 className="text-lg font-semibold text-gray-900 mb-1">
              {forecast.product_name} — {forecast.horizon_days}-Day Forecast
            </h2>
            <p className="text-sm text-gray-500 mb-4">Predicted daily sales with confidence band</p>
            <ResponsiveContainer width="100%" height={400}>
              <AreaChart data={forecast.predictions}>
                <defs>
                  <linearGradient id="confBand" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.15} />
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="predLine" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#f97316" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#f97316" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis
                  dataKey="date"
                  tickFormatter={(d) => new Date(d).toLocaleDateString('en-IN', { day: '2-digit', month: 'short' })}
                  tick={{ fontSize: 10 }}
                  interval={Math.floor(forecast.predictions.length / 8)}
                />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip
                  formatter={(v: number, name: string) => [v.toFixed(1), name === 'predicted_qty' ? 'Predicted' : name === 'upper_bound' ? 'Upper' : 'Lower']}
                  labelFormatter={(l) => new Date(l).toLocaleDateString('en-IN', { day: 'numeric', month: 'long' })}
                />
                <Legend />
                <Area type="monotone" dataKey="upper_bound" stroke="transparent" fill="url(#confBand)" name="Confidence Band (Upper)" />
                <Area type="monotone" dataKey="lower_bound" stroke="transparent" fill="#fff" name="Confidence Band (Lower)" />
                <Area type="monotone" dataKey="predicted_qty" stroke="#f97316" fill="url(#predLine)" strokeWidth={2} name="Predicted Qty" dot={false} />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          {/* Predictions Table */}
          <div className="bg-white rounded-xl border border-gray-200 p-5">
            <h3 className="text-lg font-semibold text-gray-900 mb-3">Detailed Predictions</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-2 px-3 font-medium text-gray-500">Date</th>
                    <th className="text-right py-2 px-3 font-medium text-gray-500">Predicted Qty</th>
                    <th className="text-right py-2 px-3 font-medium text-gray-500">Lower Bound</th>
                    <th className="text-right py-2 px-3 font-medium text-gray-500">Upper Bound</th>
                  </tr>
                </thead>
                <tbody>
                  {forecast.predictions.slice(0, 15).map((p, i) => (
                    <tr key={i} className="border-b border-gray-100 hover:bg-gray-50">
                      <td className="py-2 px-3">{new Date(p.date).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })}</td>
                      <td className="py-2 px-3 text-right font-medium">{p.predicted_qty}</td>
                      <td className="py-2 px-3 text-right text-gray-500">{p.lower_bound}</td>
                      <td className="py-2 px-3 text-right text-gray-500">{p.upper_bound}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
              {forecast.predictions.length > 15 && (
                <p className="text-center text-xs text-gray-400 mt-2">Showing first 15 of {forecast.predictions.length} predictions</p>
              )}
            </div>
          </div>
        </>
      )}

      {!forecast && !loading && (
        <div className="bg-white rounded-xl border border-gray-200 p-12 text-center">
          <TrendingUp className="w-12 h-12 text-gray-300 mx-auto mb-3" />
          <p className="text-gray-500">Select a product and click "Run Forecast" to generate predictions</p>
        </div>
      )}
    </div>
  );
}
