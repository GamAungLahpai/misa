import { useEffect, useState } from 'react'

export default function useTheme() {
  const [theme, setTheme] = useState(() => {
    try {
      const saved = localStorage.getItem('misa.theme')
      return ['light', 'dark', 'system'].includes(saved) ? saved : 'system'
    } catch { return 'system' }
  })

  useEffect(() => {
    const media = window.matchMedia('(prefers-color-scheme: dark)')
    const apply = () => {
      const dark = theme === 'dark' || (theme === 'system' && media.matches)
      document.documentElement.dataset.theme = dark ? 'dark' : 'light'
      document.querySelector('meta[name="theme-color"]').content = dark ? '#191a18' : '#faf9f6'
    }
    apply()
    media.addEventListener('change', apply)
    return () => media.removeEventListener('change', apply)
  }, [theme])

  function changeTheme(value) {
    setTheme(value)
    try { localStorage.setItem('misa.theme', value) } catch { /* Still applies for this visit. */ }
  }

  return [theme, changeTheme]
}
