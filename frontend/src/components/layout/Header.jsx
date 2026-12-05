import { PanelLeftOpen, SquarePen } from 'lucide-react'

export default function Header({ sidebarOpen, onOpenSidebar, onNew }) {
  return (
    <header className="main-header">
      <div className="flex items-center gap-3">
        {!sidebarOpen && <button className="icon-button" aria-label="Open sidebar" aria-expanded={sidebarOpen} aria-controls="conversation-sidebar" onClick={onOpenSidebar}><PanelLeftOpen size={20} /></button>}
        <span className="header-name">MISA</span><span className="header-caption">Your academic companion</span>
      </div>
      <button className="icon-button" aria-label="New conversation" title="New conversation" onClick={onNew}><SquarePen size={19} /></button>
    </header>
  )
}
