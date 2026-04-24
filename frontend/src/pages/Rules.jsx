import { useEffect, useState } from 'react'
import { getRules, createRule, updateRule, deleteRule, toggleRule } from '../api'
import { Plus, Edit2, Trash2, Power, X } from 'lucide-react'

const DEFAULT_TEMPLATE = `请判断以下帖子内容是否符合要求。

帖子标题：{title}
帖子内容：{content}
来源：{url}

判断标准：
1. 内容是否有实际价值（非纯广告、非垃圾信息）
2. 内容是否与主题相关
3. 内容质量是否达标

请返回 JSON：{"passed": true/false, "confidence": 0.0-1.0, "reason": "理由"}`

function RuleModal({ rule, onClose, onSave }) {
  const [form, setForm] = useState(
    rule || {
      name: '',
      description: '',
      prompt_template: DEFAULT_TEMPLATE,
      pass_label: 'PASS',
      reject_label: 'REJECT',
      threshold: 0.7,
      enabled: true,
      priority: 0,
    }
  )

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (rule) {
      await updateRule(rule.id, form)
    } else {
      await createRule(form)
    }
    onSave()
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-bold">{rule ? '编辑规则' : '新建规则'}</h3>
          <button onClick={onClose} className="p-1 hover:bg-gray-100 rounded"><X size={20} /></button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="label">规则名称 *</label>
            <input className="input" value={form.name} onChange={e => setForm({...form, name: e.target.value})} required placeholder="例：过滤广告帖" />
          </div>

          <div>
            <label className="label">描述</label>
            <input className="input" value={form.description} onChange={e => setForm({...form, description: e.target.value})} placeholder="可选" />
          </div>

          <div>
            <label className="label">
              LLM 提示词模板 *
              <span className="text-gray-400 font-normal ml-2">可用变量: {'{title}'} {'{content}'} {'{url}'} {'{author}'}</span>
            </label>
            <textarea
              className="input h-48 font-mono text-sm"
              value={form.prompt_template}
              onChange={e => setForm({...form, prompt_template: e.target.value})}
              required
            />
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="label">通过标签</label>
              <input className="input" value={form.pass_label} onChange={e => setForm({...form, pass_label: e.target.value})} />
            </div>
            <div>
              <label className="label">拒绝标签</label>
              <input className="input" value={form.reject_label} onChange={e => setForm({...form, reject_label: e.target.value})} />
            </div>
            <div>
              <label className="label">置信度阈值</label>
              <input className="input" type="number" min="0" max="1" step="0.1" value={form.threshold} onChange={e => setForm({...form, threshold: parseFloat(e.target.value)})} />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">优先级</label>
              <input className="input" type="number" value={form.priority} onChange={e => setForm({...form, priority: parseInt(e.target.value)})} />
            </div>
            <div className="flex items-end">
              <label className="flex items-center gap-2">
                <input type="checkbox" checked={form.enabled} onChange={e => setForm({...form, enabled: e.target.checked})} className="rounded" />
                <span className="text-sm">启用</span>
              </label>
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

export default function Rules() {
  const [rules, setRules] = useState([])
  const [modal, setModal] = useState(null) // null | 'new' | rule object

  const load = () => getRules().then(r => setRules(r.data))
  useEffect(() => { load() }, [])

  const handleDelete = async (id) => {
    if (!confirm('确定删除这条规则？')) return
    await deleteRule(id)
    load()
  }

  const handleToggle = async (id) => {
    await toggleRule(id)
    load()
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">📋 筛选规则</h2>
        <button onClick={() => setModal('new')} className="btn-primary flex items-center gap-2">
          <Plus size={16} /> 新建规则
        </button>
      </div>

      {rules.length === 0 ? (
        <div className="card text-center py-12 text-gray-500">
          <p className="text-lg mb-2">还没有筛选规则</p>
          <p className="text-sm">点击「新建规则」开始，定义什么样的帖子应该通过筛选</p>
        </div>
      ) : (
        <div className="space-y-3">
          {rules.map(rule => (
            <div key={rule.id} className="card flex items-center justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-3">
                  <h4 className="font-bold">{rule.name}</h4>
                  <span className={`badge-${rule.enabled ? 'pass' : 'reject'}`}>
                    {rule.enabled ? '启用' : '禁用'}
                  </span>
                  <span className="text-xs text-gray-400">优先级 {rule.priority}</span>
                </div>
                {rule.description && <p className="text-sm text-gray-500 mt-1">{rule.description}</p>}
                <p className="text-xs text-gray-400 mt-1">
                  阈值: {rule.threshold} · 创建: {new Date(rule.created_at).toLocaleDateString('zh-CN')}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <button onClick={() => handleToggle(rule.id)} className={`p-2 rounded-lg ${rule.enabled ? 'text-green-600 hover:bg-green-50' : 'text-gray-400 hover:bg-gray-100'}`}>
                  <Power size={16} />
                </button>
                <button onClick={() => setModal(rule)} className="p-2 text-blue-600 hover:bg-blue-50 rounded-lg">
                  <Edit2 size={16} />
                </button>
                <button onClick={() => handleDelete(rule.id)} className="p-2 text-red-500 hover:bg-red-50 rounded-lg">
                  <Trash2 size={16} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {modal && (
        <RuleModal
          rule={modal === 'new' ? null : modal}
          onClose={() => setModal(null)}
          onSave={() => { setModal(null); load() }}
        />
      )}
    </div>
  )
}
