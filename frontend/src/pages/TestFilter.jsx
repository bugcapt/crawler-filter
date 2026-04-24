import { useState } from 'react'
import { checkPost } from '../api'
import { Send, CheckCircle, XCircle, Clock, Zap } from 'lucide-react'

export default function TestFilter() {
  const [form, setForm] = useState({
    source: 'manual-test',
    title: '',
    content: '',
    url: '',
    author: '',
  })
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setResult(null)
    try {
      const res = await checkPost({ post: form })
      setResult(res.data)
    } catch (err) {
      setResult({ error: err.response?.data?.detail || err.message })
    }
    setLoading(false)
  }

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">🧪 测试筛选</h2>

      <div className="grid grid-cols-2 gap-6">
        {/* Input */}
        <div className="card">
          <h3 className="font-bold mb-4">提交帖子</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="label">来源标识</label>
              <input className="input" value={form.source} onChange={e => setForm({...form, source: e.target.value})} placeholder="manual-test" />
            </div>
            <div>
              <label className="label">标题</label>
              <input className="input" value={form.title} onChange={e => setForm({...form, title: e.target.value})} placeholder="帖子标题" />
            </div>
            <div>
              <label className="label">内容 *</label>
              <textarea className="input h-40" value={form.content} onChange={e => setForm({...form, content: e.target.value})} required placeholder="粘贴要测试的帖子内容..." />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="label">链接</label>
                <input className="input" value={form.url} onChange={e => setForm({...form, url: e.target.value})} placeholder="https://..." />
              </div>
              <div>
                <label className="label">作者</label>
                <input className="input" value={form.author} onChange={e => setForm({...form, author: e.target.value})} />
              </div>
            </div>
            <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2">
              {loading ? <Clock className="animate-spin" size={16} /> : <Send size={16} />}
              {loading ? '筛选中...' : '提交筛选'}
            </button>
          </form>
        </div>

        {/* Output */}
        <div className="card">
          <h3 className="font-bold mb-4">筛选结果</h3>
          {!result ? (
            <div className="text-center py-12 text-gray-400">
              <Zap size={48} className="mx-auto mb-3 opacity-30" />
              <p>提交帖子后，这里会显示筛选结果</p>
            </div>
          ) : result.error ? (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-red-700">
              ❌ {result.error}
            </div>
          ) : (
            <div className="space-y-4">
              {/* Overall */}
              <div className={`flex items-center gap-3 p-4 rounded-lg ${result.passed ? 'bg-green-50' : 'bg-red-50'}`}>
                {result.passed
                  ? <CheckCircle className="text-green-600" size={24} />
                  : <XCircle className="text-red-500" size={24} />
                }
                <div>
                  <div className={`font-bold text-lg ${result.passed ? 'text-green-700' : 'text-red-700'}`}>
                    {result.passed ? '✅ 通过' : '❌ 未通过'}
                  </div>
                  <div className="text-sm text-gray-500">
                    {result.passed_rules}/{result.total_rules} 条规则通过 · 帖子 ID: {result.post_id}
                  </div>
                </div>
              </div>

              {/* Per-rule results */}
              {result.results.map((r, i) => (
                <div key={i} className="border rounded-lg p-4 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className={`badge-${r.passed ? 'pass' : 'reject'}`}>
                      {r.passed ? '通过' : '拒绝'}
                    </span>
                    <span className="text-xs text-gray-400">
                      置信度: {(r.confidence * 100).toFixed(0)}% · {r.llm_model} · {r.llm_latency_ms}ms
                    </span>
                  </div>
                  <p className="text-sm text-gray-700">{r.reason}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
