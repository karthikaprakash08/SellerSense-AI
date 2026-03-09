import { useState, useEffect } from 'react';
import { sentimentApi, dashboardApi } from '../../services/api';
import { Product, SentimentSummary, ReviewItem } from '../../types';
import {
  PieChart, Pie, Cell, ResponsiveContainer, Tooltip,
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
} from 'recharts';
import { Star, RefreshCw, AlertTriangle, ThumbsUp, ThumbsDown, Minus } from 'lucide-react';
import { useAuth } from '../../hooks/useAuth';
import clsx from 'clsx';

const SENT_COLORS = { positive: '#10b981', neutral: '#f59e0b', negative: '#ef4444' };

export default function SentimentPage() {
  const { user } = useAuth();
  const [products, setProducts] = useState<Product[]>([]);
  const [summary, setSummary] = useState<SentimentSummary | null>(null);
  const [reviews, setReviews] = useState<ReviewItem[]>([]);
  const [selectedProduct, setSelectedProduct] = useState<number | null>(null);
  const [issues, setIssues] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [tab, setTab] = useState<'overview' | 'reviews' | 'issues'>('overview');

  useEffect(() => {
    dashboardApi.getProducts().then((res) => {
      setProducts(res.data);
      if (res.data.length > 0) setSelectedProduct(res.data[0].id);
    });
  }, []);

  const fetchSummary = async () => {
    if (!user) return;
    setLoading(true);
    try {
      const res = await sentimentApi.getSummary(user.id);
      setSummary(res.data);
    } catch {
      alert('Failed to load sentiment summary');
    } finally {
      setLoading(false);
    }
  };

  const fetchReviews = async () => {
    if (!selectedProduct) return;
    setLoading(true);
    try {
      const res = await sentimentApi.getReviews(selectedProduct);
      setReviews(res.data);
    } catch {
      alert('Failed to load reviews');
    } finally {
      setLoading(false);
    }
  };

  const fetchIssues = async () => {
    if (!selectedProduct) return;
    setLoading(true);
    try {
      const res = await sentimentApi.getIssues(selectedProduct);
      setIssues(res.data);
    } catch {
      alert('Failed to load issues');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (user && tab === 'overview') fetchSummary();
    if (selectedProduct && tab === 'reviews') fetchReviews();
    if (selectedProduct && tab === 'issues') fetchIssues();
  }, [tab, selectedProduct]);

  const pieData = summary
    ? [
        { name: 'Positive', value: summary.positive_count, color: SENT_COLORS.positive },
        { name: 'Neutral', value: summary.neutral_count, color: SENT_COLORS.neutral },
        { name: 'Negative', value: summary.negative_count, color: SENT_COLORS.negative },
      ]
    : [];

  const aspectData = summary
    ? [
        { name: 'Quality', score: (summary.avg_quality_score * 100).toFixed(0) },
        { name: 'Delivery', score: (summary.avg_delivery_score * 100).toFixed(0) },
        { name: 'Packaging', score: (summary.avg_packaging_score * 100).toFixed(0) },
      ]
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Review Sentiment Analysis</h1>
        <p className="text-sm text-gray-500">Bilingual (Hindi + English) review analysis with aspect scoring</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-gray-100 rounded-lg p-1 w-fit">
        {(['overview', 'reviews', 'issues'] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={clsx(
              'px-4 py-2 text-sm font-medium rounded-md transition-colors capitalize',
              tab === t ? 'bg-white text-gray-900 shadow-sm' : 'text-gray-500 hover:text-gray-700'
            )}
          >
            {t}
          </button>
        ))}
      </div>

      {/* Product selector for reviews & issues tabs */}
      {tab !== 'overview' && (
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <div className="flex gap-4 items-end">
            <div className="flex-1">
              <label className="block text-sm font-medium text-gray-700 mb-1">Product</label>
              <select
                value={selectedProduct || ''}
                onChange={(e) => setSelectedProduct(Number(e.target.value))}
                className="w-full px-3 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-orange-500"
              >
                {products.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>
          </div>
        </div>
      )}

      {loading && (
        <div className="flex items-center justify-center h-32">
          <RefreshCw className="w-5 h-5 animate-spin text-gray-400" />
        </div>
      )}

      {/* Overview Tab */}
      {tab === 'overview' && summary && !loading && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <span className="text-sm text-gray-500">Total Reviews</span>
              <p className="text-2xl font-bold text-gray-900 mt-1">{summary.total_reviews}</p>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <span className="text-sm text-gray-500">Average Rating</span>
              <p className="text-2xl font-bold text-yellow-500 mt-1">
                {'★'.repeat(Math.round(summary.avg_rating))} {summary.avg_rating.toFixed(1)}
              </p>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <div className="flex items-center gap-2">
                <ThumbsUp className="w-4 h-4 text-green-500" />
                <span className="text-sm text-gray-500">Positive</span>
              </div>
              <p className="text-2xl font-bold text-green-600 mt-1">{summary.positive_pct.toFixed(0)}%</p>
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <div className="flex items-center gap-2">
                <ThumbsDown className="w-4 h-4 text-red-500" />
                <span className="text-sm text-gray-500">Negative</span>
              </div>
              <p className="text-2xl font-bold text-red-600 mt-1">{summary.negative_pct.toFixed(0)}%</p>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Sentiment Pie */}
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Sentiment Distribution</h2>
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie
                    data={pieData}
                    cx="50%"
                    cy="50%"
                    innerRadius={55}
                    outerRadius={95}
                    dataKey="value"
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  >
                    {pieData.map((entry, i) => (
                      <Cell key={i} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Aspect Scores */}
            <div className="bg-white rounded-xl border border-gray-200 p-5">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Aspect Scores</h2>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={aspectData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="score" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Trending Issues */}
          {summary.trending_issues.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-5">
              <h3 className="text-lg font-semibold text-yellow-800 flex items-center gap-2 mb-3">
                <AlertTriangle className="w-5 h-5" /> Trending Issues
              </h3>
              <div className="flex flex-wrap gap-2">
                {summary.trending_issues.map((issue, i) => (
                  <span key={i} className="px-3 py-1.5 bg-yellow-100 text-yellow-800 text-sm font-medium rounded-full">
                    {issue}
                  </span>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      {/* Reviews Tab */}
      {tab === 'reviews' && !loading && (
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Product Reviews ({reviews.length})</h2>
          <div className="space-y-3">
            {reviews.map((review) => (
              <div key={review.id} className="p-4 border border-gray-100 rounded-lg hover:bg-gray-50">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-medium text-gray-900">{review.reviewer_name || 'Anonymous'}</span>
                    <span className="text-xs text-yellow-600">{'★'.repeat(review.rating || 0)}</span>
                    <span
                      className={clsx(
                        'px-2 py-0.5 text-xs font-medium rounded-full',
                        review.sentiment === 'positive' && 'bg-green-100 text-green-700',
                        review.sentiment === 'negative' && 'bg-red-100 text-red-700',
                        review.sentiment === 'neutral' && 'bg-yellow-100 text-yellow-700'
                      )}
                    >
                      {review.sentiment || 'unknown'}
                    </span>
                    {review.language === 'hi' && (
                      <span className="px-2 py-0.5 text-xs bg-blue-100 text-blue-700 rounded-full">Hindi</span>
                    )}
                  </div>
                  <span className="text-xs text-gray-400">
                    {review.review_date && new Date(review.review_date).toLocaleDateString('en-IN')}
                  </span>
                </div>
                <p className="text-sm text-gray-700">{review.text}</p>
                {review.sentiment_score && (
                  <div className="flex gap-4 mt-2 text-xs text-gray-400">
                    <span>Confidence: {(review.sentiment_score * 100).toFixed(0)}%</span>
                    {review.aspect_quality && <span>Quality: {(review.aspect_quality * 100).toFixed(0)}%</span>}
                    {review.aspect_delivery && <span>Delivery: {(review.aspect_delivery * 100).toFixed(0)}%</span>}
                  </div>
                )}
              </div>
            ))}
            {reviews.length === 0 && <p className="text-gray-400 text-center py-8">No reviews found</p>}
          </div>
        </div>
      )}

      {/* Issues Tab */}
      {tab === 'issues' && !loading && issues && (
        <div className="bg-white rounded-xl border border-gray-200 p-5">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Issue Clusters — {issues.product_name}</h2>
          <div className="space-y-4">
            {issues.clusters.map((cluster: any, i: number) => (
              <div key={i} className="p-4 border border-gray-200 rounded-lg">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold text-gray-900 flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-red-500" />
                    {cluster.issue}
                  </h3>
                  <span className="px-2 py-1 bg-red-50 text-red-700 text-xs font-medium rounded-full">
                    {cluster.count} complaints
                  </span>
                </div>
                <div className="space-y-2">
                  {cluster.examples?.map((ex: string, j: number) => (
                    <p key={j} className="text-sm text-gray-600 pl-4 border-l-2 border-red-200">{ex}</p>
                  ))}
                </div>
              </div>
            ))}
            {issues.clusters.length === 0 && (
              <p className="text-gray-400 text-center py-8">No negative issues found — great job! 🎉</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
