import { useState, useRef, useEffect } from 'react';
import { copilotApi } from '../../services/api';
import { CopilotMessage } from '../../types';
import { Bot, Send, User, Sparkles, RefreshCw, Zap, AlertCircle } from 'lucide-react';
import clsx from 'clsx';

const SUGGESTIONS = [
  { text: "Show my sales overview", emoji: "📊" },
  { text: "Why are my sales dropping in Maharashtra?", emoji: "📉" },
  { text: "Mera Maharashtra mein sales kyun gir raha hai?", emoji: "🇮🇳" },
  { text: "Recommend pricing for my top product", emoji: "💰" },
  { text: "Show review sentiment summary", emoji: "📝" },
  { text: "What's my demand forecast for next month?", emoji: "🔮" },
];

/** Simple markdown-to-JSX: bold, bullet lists, line breaks */
function renderMarkdown(text: string) {
  const lines = text.split('\n');
  return lines.map((line, i) => {
    // Bold: **text**
    const parts = line.split(/(\*\*[^*]+\*\*)/g).map((part, j) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={j}>{part.slice(2, -2)}</strong>;
      }
      // Links: [text](url)
      const linkParts = part.split(/(\[[^\]]+\]\([^)]+\))/g).map((lp, k) => {
        const linkMatch = lp.match(/\[([^\]]+)\]\(([^)]+)\)/);
        if (linkMatch) {
          return <a key={k} href={linkMatch[2]} target="_blank" rel="noopener noreferrer" className="text-orange-600 underline">{linkMatch[1]}</a>;
        }
        return lp;
      });
      return <span key={j}>{linkParts}</span>;
    });

    // Bullet point
    if (line.trim().startsWith('- ') || line.trim().startsWith('• ')) {
      return <div key={i} className="ml-3 flex gap-1"><span>•</span><span>{parts}</span></div>;
    }

    // Numbered list
    const numMatch = line.trim().match(/^(\d+)\.\s/);
    if (numMatch) {
      return <div key={i} className="ml-3">{parts}</div>;
    }

    // Heading with ##
    if (line.trim().startsWith('## ')) {
      return <div key={i} className="font-bold mt-2 mb-1">{line.replace(/^##\s*/, '')}</div>;
    }

    // Horizontal rule
    if (line.trim() === '---') {
      return <hr key={i} className="my-2 border-gray-300" />;
    }

    // Empty line
    if (line.trim() === '') {
      return <div key={i} className="h-1" />;
    }

    return <div key={i}>{parts}</div>;
  });
}

export default function CopilotPage() {
  const [messages, setMessages] = useState<CopilotMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [llmProvider, setLlmProvider] = useState<{ provider: string | null; active: boolean; message: string } | null>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Check LLM provider status on mount
  useEffect(() => {
    copilotApi.getProvider?.()
      .then((res: { data: { provider: string | null; active: boolean; message: string } }) => setLlmProvider(res.data))
      .catch(() => setLlmProvider({ provider: null, active: false, message: 'Could not check AI status' }));
  }, []);

  const sendMessage = async (text?: string) => {
    const msg = text || input.trim();
    if (!msg) return;

    const userMsg: CopilotMessage = {
      role: 'user',
      content: msg,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const res = await copilotApi.chat(msg);
      const data = res.data;
      const assistantMsg: CopilotMessage = {
        role: 'assistant',
        content: data.reply,
        intent: data.intent,
        charts: data.charts,
        recommendations: data.recommendations,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch {
      const errorMsg: CopilotMessage = {
        role: 'assistant',
        content: '❌ Sorry, something went wrong. Please try again.',
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      {/* Header */}
      <div className="mb-4">
        <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
          <Sparkles className="w-6 h-6 text-orange-500" />
          AI Business Copilot
          {llmProvider && (
            <span className={clsx(
              'ml-2 inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium',
              llmProvider.active
                ? 'bg-green-100 text-green-800'
                : 'bg-yellow-100 text-yellow-800'
            )}>
              {llmProvider.active ? (
                <><Zap className="w-3 h-3" /> AI: {llmProvider.provider?.toUpperCase()}</>
              ) : (
                <><AlertCircle className="w-3 h-3" /> Basic Mode</>
              )}
            </span>
          )}
        </h1>
        <p className="text-sm text-gray-500">
          {llmProvider?.active
            ? `Powered by real AI (${llmProvider.provider}) — Ask in Hindi or English`
            : 'Ask in Hindi or English — Set an API key for full AI responses'}
        </p>
      </div>

      {/* Chat Area */}
      <div className="flex-1 bg-white rounded-xl border border-gray-200 flex flex-col overflow-hidden">
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center">
              <div className="w-16 h-16 bg-gradient-to-br from-orange-400 to-orange-600 rounded-2xl flex items-center justify-center mb-4">
                <Bot className="w-8 h-8 text-white" />
              </div>
              <h2 className="text-xl font-semibold text-gray-900 mb-2">
                🙏 Namaste! I'm SellerSense AI
              </h2>
              <p className="text-gray-500 mb-6 max-w-md">
                Ask me anything about your business in Hindi or English. I can analyze sales, pricing, reviews, and more.
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 w-full max-w-lg">
                {SUGGESTIONS.map((s, i) => (
                  <button
                    key={i}
                    onClick={() => sendMessage(s.text)}
                    className="text-left px-4 py-3 bg-gray-50 hover:bg-orange-50 border border-gray-200 hover:border-orange-300 rounded-lg text-sm text-gray-700 transition-colors"
                  >
                    <span className="mr-2">{s.emoji}</span>
                    {s.text}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((msg, i) => (
            <div
              key={i}
              className={clsx('flex gap-3', msg.role === 'user' ? 'justify-end' : 'justify-start')}
            >
              {msg.role === 'assistant' && (
                <div className="w-8 h-8 rounded-full bg-gradient-to-br from-orange-400 to-orange-600 flex items-center justify-center flex-shrink-0 mt-1">
                  <Bot className="w-4 h-4 text-white" />
                </div>
              )}
              <div
                className={clsx(
                  'max-w-[75%] rounded-2xl px-4 py-3',
                  msg.role === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-900'
                )}
              >
                <div className="text-sm leading-relaxed">{renderMarkdown(msg.content)}</div>

                {msg.intent && (
                  <span className="inline-block mt-2 px-2 py-0.5 bg-white/20 text-xs rounded-full opacity-75">
                    Intent: {msg.intent}
                  </span>
                )}

                {msg.recommendations && msg.recommendations.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-200/50">
                    <p className="text-xs font-semibold mb-1.5 opacity-75">💡 Recommendations:</p>
                    <ul className="space-y-1">
                      {msg.recommendations.map((r, j) => (
                        <li key={j} className="text-xs opacity-90">• {r}</li>
                      ))}
                    </ul>
                  </div>
                )}

                <span className="block text-[10px] mt-1.5 opacity-50">
                  {msg.timestamp.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
                </span>
              </div>
              {msg.role === 'user' && (
                <div className="w-8 h-8 rounded-full bg-blue-600 flex items-center justify-center flex-shrink-0 mt-1">
                  <User className="w-4 h-4 text-white" />
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-gradient-to-br from-orange-400 to-orange-600 flex items-center justify-center flex-shrink-0">
                <Bot className="w-4 h-4 text-white" />
              </div>
              <div className="bg-gray-100 rounded-2xl px-4 py-3">
                <div className="flex items-center gap-2 text-sm text-gray-500">
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  {llmProvider?.active ? 'AI is thinking...' : 'Analyzing your data...'}
                </div>
              </div>
            </div>
          )}

          <div ref={chatEndRef} />
        </div>

        {/* Input */}
        <div className="border-t border-gray-200 p-4">
          <div className="flex items-center gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Ask in Hindi or English... (e.g., 'Mera sales trend kya hai?')"
              className="flex-1 px-4 py-2.5 border border-gray-300 rounded-xl focus:ring-2 focus:ring-orange-500 focus:border-orange-500"
              disabled={loading}
            />
            <button
              onClick={() => sendMessage()}
              disabled={loading || !input.trim()}
              className="p-2.5 bg-orange-500 text-white rounded-xl hover:bg-orange-600 disabled:opacity-50 transition-colors"
            >
              <Send className="w-5 h-5" />
            </button>
          </div>
          <p className="text-[10px] text-gray-400 mt-1.5 text-center">
            Powered by SellerSense AI · Supports Hindi & English · Team DEKADIA
          </p>
        </div>
      </div>
    </div>
  );
}
