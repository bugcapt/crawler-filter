import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom'
import { Filter, ListChecks, History, Settings, Activity } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Rules from './pages/Rules'
import HistoryPage from './pages/History'
import SettingsPage from './pages/Settings'
import TestFilter from './pages/TestFilter'

const navItems = [
  { to: '/', icon: Activity, label: '总览' },
  { to: '/rules', icon: ListChecks, label: '规则' },
  { to: '/test', icon: Filter, label: '测试' },
  { to: '/history', icon: History, label: '历史' },
  { to: '/settings', icon: Settings, label: '设置' },
]

function Layout({ children }) {
  return (
    <div className="min-h-screen flex">
      {/* Sidebar */}
      <aside className="w-56 bg-gray-900 text-white flex flex-col">
        <div className="p-5 border-b border-gray-700">
          <h1 className="text-lg font-bold flex items-center gap-2">
            🔍 Crawler Filter
          </h1>
          <p className="text-xs text-gray-400 mt-1">爬虫智能筛选系统</p>
        </div>
        <nav className="flex-1 p-3 space-y-1">
          {navItems.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-gray-300 hover:bg-gray-800'
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <div className="p-4 border-t border-gray-700 text-xs text-gray-500">
          v0.1.0
        </div>
      </aside>

      {/* Main */}
      <main className="flex-1 p-8 overflow-auto">
        {children}
      </main>
    </div>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/rules" element={<Rules />} />
          <Route path="/test" element={<TestFilter />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}
