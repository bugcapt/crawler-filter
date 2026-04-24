import { useEffect, useState } from 'react'
import { getHistory } from '../api'
import { CheckCircle, XCircle, ExternalLink } from 'lucide-react'

export default function HistoryPage() {
  const [data, setData] = useState(null)
  const [page, setPage] = useState(1)

  const load = (p) => getHistory({ page: p, size: 20 }).then(r => setData(r.data))

  useEffect(() => { load(page) }, [page])

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">📜 筛选历史</h2>

      {!data ? (
        <div className="card text-center py-8 text-gray-400">加载中...</div>
      ) : data.items.length === 0 ? (
        <div className="card text-center py-12 text-gray-500">
          <p className="text-lg">还没有筛选记录</p>
          <p className="text-sm mt-1">使用测试页面或 API 提交帖子后，记录会显示在这里</p>
        </div>
      ) : (
        <div className="space-y-3">
          {data.items.map(post => {
            const allPassed = post.results.every(r => r.passed)
            return (
              <div key={post.id} className="card">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      {allPassed
                        ? <CheckCircle className="text-green-500" size={16} />
                        : <XCircle className="text-red-500" size={16} />
                      }
                      <span className="font-medium">{post.title || '(无标题)'}</span>
                      <span className="text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded">
                        {post.source}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 line-clamp-2">{post.content}</p>
                    <div className="flex items-center gap-4 mt-2 text-xs text-gray-400">
                      <span>ID: {post.id}</span>
                      <span>{new Date(post.submitted_at).toLocaleString('zh-CN')}</span>
                      {post.author && <span>作者: {post.author}</span>}
                      {post.url && (
                        <a href={post.url} target="_blank" rel="noopener" className="text-blue-500 hover:underline flex items-center gap-1">
                          原文 <ExternalLink size={10} />
                        </a>
                      )}
                    </div>
                  </div>
                  <div className="ml-4 text-right space-y-1">
                    {post.results.map((r, i) => (
                      <div key={i} className={`text-xs ${r.passed ? 'text-green-600' : 'text-red-500'}`}>
                        {r.passed ? '✓' : '✗'} 规则#{r.rule_id} ({(r.confidence * 100).toFixed(0)}%)
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            )
          })}

          {/* Pagination */}
          <div className="flex justify-center gap-2 pt-4">
            <button onClick={() => setPage(p => Math.max(1, p - 1))} disabled={page <= 1} className="btn-secondary disabled:opacity-50">上一页</button>
            <span className="px-4 py-2 text-sm text-gray-500">第 {page} 页</span>
            <button onClick={() => setPage(p => p + 1)} disabled={data.items.length < 20} className="btn-secondary disabled:opacity-50">下一页</button>
          </div>
        </div>
      )}
    </div>
  )
}
