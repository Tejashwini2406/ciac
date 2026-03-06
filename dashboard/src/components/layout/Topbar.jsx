import React, { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Menu, Search, Moon, Sun, Globe } from 'lucide-react'
import LanguageSwitcher from '../ui/LanguageSwitcher'
import ThemeToggle from '../ui/ThemeToggle'

export default function Topbar({
  onMenuClick,
  theme,
  onThemeToggle,
}) {
  const { t } = useTranslation()
  const [searchFocus, setSearchFocus] = useState(false)

  return (
    <header className="bg-white dark:bg-slate-800 border-b border-gray-200 dark:border-slate-700 px-6 py-4 flex items-center justify-between">
      {/* Left: Menu + Search */}
      <div className="flex items-center gap-4 flex-1">
        <button
          onClick={onMenuClick}
          className="text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white"
        >
          <Menu size={24} />
        </button>

        <div
          className={`relative flex-1 max-w-md transition-all ${
            searchFocus ? 'ring-2 ring-cyan-500' : ''
          }`}
        >
          <Search
            size={20}
            className="absolute left-3 top-2.5 text-gray-400"
          />
          <input
            type="text"
            placeholder={t('search')}
            onFocus={() => setSearchFocus(true)}
            onBlur={() => setSearchFocus(false)}
            className="w-full pl-10 pr-4 py-2 rounded-lg bg-gray-100 dark:bg-slate-700 text-gray-900 dark:text-white border border-gray-300 dark:border-slate-600 focus:outline-none"
          />
        </div>
      </div>

      {/* Right: Controls */}
      <div className="flex items-center gap-4">
        {/* Theme Toggle */}
        <ThemeToggle theme={theme} onToggle={onThemeToggle} />

        {/* Language Switcher */}
        <LanguageSwitcher />

        {/* User Avatar */}
        <div className="flex items-center gap-2 pl-4 border-l border-gray-200 dark:border-slate-700">
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-cyan-400 to-blue-500 flex items-center justify-center text-white font-bold">
            JD
          </div>
        </div>
      </div>
    </header>
  )
}
