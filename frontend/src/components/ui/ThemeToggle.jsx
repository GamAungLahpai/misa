import { Monitor, Moon, Sun } from 'lucide-react'

const modes = [
  { value: 'light', label: 'Light', Icon: Sun },
  { value: 'dark', label: 'Dark', Icon: Moon },
  { value: 'system', label: 'System', Icon: Monitor },
]

export default function ThemeToggle({ theme, onChange }) {
  return (
    <fieldset className="theme-control">
      <legend>Appearance</legend>
      <div className="theme-options">
        {modes.map(({ value, label, Icon }) => (
          <button key={value} type="button" aria-pressed={theme === value} onClick={() => onChange(value)}>
            <Icon size={15} aria-hidden="true" />{label}
          </button>
        ))}
      </div>
    </fieldset>
  )
}
