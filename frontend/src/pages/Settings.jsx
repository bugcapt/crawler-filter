import { useEffect, useState } from 'react'
import {
  getLLMConfigs, createLLMConfig, updateLLMConfig, deleteLLMConfig,
  toggleLLMConfig, testLLM, reloadLLM,
} from '../api'
import { Plus, Edit2, Trash2, Power, Wifi, RefreshCw, X, Loader2 } from 'lucide-react'

function LLMModal({ config, onClose, onSave }) {
  const [form, setForm] = useState(
    config || {
      name: '',
      api_base: 'https://api.openai.com',
      api_key: '',
      model: 'gpt-4o-mini',
      enabled: true,
      priority: 0,
      max_rpm: 60,
    }
  )

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (config) {
      await updateLLMConfig(config.id, form)
    } else {
      await createLLMConfig(form)
    }
    onSave()
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-2xl w-full max-w-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-bold">{config ? '编辑 LLM 配置' : '添加 LLM 配置'}</h3>
          <button onClick={onClose} className="p-1 hover:bg-gray-100 rounded"><X size={20} /></button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="label">名称</label>
            <input className="input" value={form.name} onChange={e => setForm({...form, name: e.target.value})} required placeholder="例：OpenAI 主力" />
          </div>

          <div>
            <label className="label">API 地址</label>
            <input className="input" value={form.api_base} onChange={e => setForm({...form, api_base: e.target.value})} required placeholder="https://api.openai.com" />
            <p className="text-xs text-gray-400 mt-1">OpenAI: https://api.openai.com · DeepSeek: https://api.deepseek.com · 通义: https://dashscope.aliyuncs.com/compatible-mode</p>
          </div>

          <div>
            <label className="label">API Key</label>
            <input className="input" type="password" value={form.api_key} onChange={e => setForm({...form, api_key: e.target.value})} required placeholder="sk-..." />
          </div>

          <div>
            <label className="label">模型</label>
            <input className="input" value={form.model} onChange={e => setForm({...form, model: e.target.value})} required placeholder="gpt-4o-mini" />
            <p className="text-xs text-gray-400 mt-1">例：gpt-4o-mini / deepseek-chat / qwen-plus</p>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">优先级</label>
              <input className="input" type="number" value={form.priority} onChange={e => setForm({...form, priority: parseInt(e.target.value)})} />
              <p className="text-xs text-gray-400">越大越优先使用</p>
            </div>
            <div>
              <label className="label">最大 RPM</label>
              <input className="input" type="number" value={form.max_rpm} onChange={e => setForm({...form, max_rpm: parseInt(e.target.value)})} />
            </div>
          </div>

          <div className="flex justify-end gap-3 pt-4 border-t">
            <button type="button" onClick={onClose} className="btn-secondary">取消</button>
            <button type="submit" className="btn-primary">保存</button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function SettingsPage() {
  const [configs, setConfigs] = useState([])
  const [modal, setModal] = useState(null)
  const [testing, setTesting] = useState(null)
  const [testResults, setTestResults] = useState({})

  const load = () => getLLMConfigs().then(r => setConfigs(r.data))
  useEffect(() => { load() }, [])

  const handleDelete = async (id) => {
    if (!confirm('确定删除？')) return
    await deleteLLMConfig(id)
    load()
  }

  const handleToggle = async (id) => {
    await toggleLLMConfig(id)
    load()
  }

  const handleTest = async (id) => {
    setTesting(id)
    try {
      const res = await testLLM(id)
      setTestResults(prev => ({ ...prev, [id]: res.data }))
    } catch (err) {
      setTestResults(prev => ({ ...prev, [id]: { success: false, error: err.message } }))
    }
    setTesting(null)
  }

  const handleReload = async () => {
    await reloadLLM()
    load()
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">⚙️ LLM 设置</h2>
        <div className="flex gap-2">
          <button onClick={handleReload} className="btn-secondary flex items-center gap-2">
            <RefreshCw size={14} /> 重载端点
          </button>
          <button onClick={() => setModal('new')} className="btn-primary flex items-center gap-2">
            <Plus size={16} /> 添加 API
          </button>
        </div>
      </div>

      {/* Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6 text-sm text-blue-800">
        <strong>💡 多 API 降级策略：</strong>系统按优先级从高到低调用 LLM，如果某个 API 调用失败，自动切换到下一个备用 API。
        同优先级随机轮询。连续失败 5 次的端点会被暂时跳过，5 分钟后自动恢复。
      </div>

      {configs.length === 0 ? (
        <div className="card text-center py-12 text-gray-500">
          <p className="text-lg mb-2">还没有 LLM 配置</p>
          <p className="text-sm">添加至少一个 LLM API 才能使用筛选功能</p>
        </div>
      ) : (
        <div className="space-y-3">
          {configs.map(cfg => (
            <div key={cfg.id} className="card">
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3">
                    <h4 className="font-bold">{cfg.name}</h4>
                    <span className={`badge-${cfg.enabled ? 'pass' : 'reject'}`}>
                      {cfg.enabled ? '启用' : '禁用'}
                    </span>
                    <span className="text-xs text-gray-400">优先级 {cfg.priority}</span>
                  </div>
                  <div className="text-sm text-gray-500 mt-1 space-x-4">
                    <span>模型: <code className="bg-gray-100 px-1 rounded">{cfg.model}</code></span>
                    <span>API: {cfg.api_base}</span>
                    <span>Key: {cfg.api_key}</span>
                    <span>RPM: {cfg.max_rpm}</span>
                  </div>

                  {/* Test result */}
                  {testResults[cfg.id] && (
                    <div className={`mt-2 text-sm p-2 rounded ${testResults[cfg.id].success ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                      {testResults[cfg.id].success
                        ? `✅ 连通正常 · ${testResults[cfg.id].response}`
                        : `❌ 连接失败 · ${testResults[cfg.id].error}`
                      }
                    </div>
                  )}
                </div>

                <div className="flex items-center gap-2">
                  <button
                    onClick={() => handleTest(cfg.id)}
                    disabled={testing === cfg.id}
                    className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg"
                    title="测试连通性"
                  >
                    {testing === cfg.id ? <Loader2 className="animate-spin" size={16} /> : <Wifi size={16} />}
                  </button>
                  <button onClick={() => handleToggle(cfg.id)} className={`p-2 rounded-lg ${cfg.enabled ? 'text-green-600 hover:bg-green-50' : 'text-gray-400 hover:bg-gray-100'}`}>
                    <Power size={16} />
                  </button>
                  <button onClick={() => setModal(cfg)} className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg">
                    <Edit2 size={16} />
                  </button>
                  <button onClick={() => handleDelete(cfg.id)} className="p-2 text-red-500 hover:bg-red-50 rounded-lg">
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {modal && (
        <LLMModal
          config={modal === 'new' ? null : modal}
          onClose={() => setModal(null)}
          onSave={() => { setModal(null); load() }}
        />
      )}
    </div>
  )
}
