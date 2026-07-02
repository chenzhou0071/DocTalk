import { Outlet, Link, useLocation } from 'react-router-dom'
import { MessageSquare, Database } from 'lucide-react'
import './Layout.css'

function Layout() {
  const location = useLocation()

  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="sidebar-header">
          <h1>AI 助手</h1>
        </div>
        <nav className="sidebar-nav">
          <Link
            to="/chat"
            className={`nav-item ${location.pathname.startsWith('/chat') ? 'active' : ''}`}
          >
            <MessageSquare size={20} />
            <span>对话</span>
          </Link>
          <Link
            to="/knowledge"
            className={`nav-item ${location.pathname === '/knowledge' ? 'active' : ''}`}
          >
            <Database size={20} />
            <span>知识库</span>
          </Link>
        </nav>
      </aside>
      <main className="main-content">
        <Outlet />
      </main>
    </div>
  )
}

export default Layout
