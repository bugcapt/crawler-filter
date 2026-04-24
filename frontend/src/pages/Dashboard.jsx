import { useEffect, useState } from 'react'
import { getStats, getHealth } from '../api'
import { Activity, FileText, ListChecks, CheckCircle, XCircle, Cpu } from 'lucide-react'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [health, setHealth] = useState(null)

  useEffect(() => {
    getStats().then(r => setStats(r.data)).catch(() => {})
    getHealth().then(r => setHealth(r.data)).catch(() => {})
  }, [])

  const cards = stats ? [
    { label: '总帖子数', value: stats.total_posts, icon: FileText, color: 'blue' },
    { label: '筛选规则', value: stats.total_rules, icon: ListChecks, color: 'purple' },
    { label: '通过率', value: `${stats.pass_rate}%`, icon: CheckCircle, color: 'green' },
    { label: '今日帖子', value: stats.posts_today, icon: Activity, color: 'orange' },
    { label: 'LLM 配置', value: stats.llm_configs, icon: Cpu, color: 'cyan' },
    { label: '筛选次数', value: stats.total_results, icon: XCircle, color: 'gray' },
  ] : []

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6">📊 系统总览</h2>

      {/* Health */}
      {health && (
        <div className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-sm mb-6 ${
          health.status === 'ok' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
        }`}>
          <span className={`w-2 h-2 rounded-full ${health.status === 'ok' ? 'bg-green-500' : 'bg-red-500'}`} />
          系统运行中 · LLM 端点 {health.llm_available}/{health.llm_endpoints} 可用
        </div>
      )}

      {/* Stats Cards */}
      <div className="grid grid-cols-3 gap-5">
        {cards.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="card flex items-center gap-4">
            <div className={`w-12 h-12 rounded-xl bg-${color}-100 flex items-center justify-center`}>
              <Icon className={`text-${color}-600`} size={22} />
            </div>
            <div>
              <div className="text-2xl font-bold">{value}</div>
              <div className="text-sm text-gray-500">{label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Quick Start */}
      <div className="card mt-6">
        <h3 className="font-bold text-lg mb-3">🚀 快速开始</h3>
        <div className="space-y-2 text-sm text-gray-600">
          <p><strong>1.</strong> 前往 <span className="text-blue-600">设置</span> 页面，添加 LLM API 配置（支持 OpenAI / DeepSeek / 通义千问等兼容接口）</p>
          <p><strong>2.</strong> 前往 <span className="text-blue-600">规则</span> 页面，创建筛选规则（定义什么样的帖子应该通过）</p>
          <p><strong>3.</strong> 前往 <span className="text-blue-600">测试</span> 页面，手动提交帖子测试筛选效果</p>
          <p><strong>4.</strong> 爬虫通过 API 提交帖子：<code className="bg-gray-100 px-2 py-0.5 rounded">POST /api/filter/check</code></p>
        </div>
      </div>
    </div>
  )
}
