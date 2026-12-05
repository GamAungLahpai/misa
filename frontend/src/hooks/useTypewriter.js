import { useEffect, useState } from 'react'

export default function useTypewriter(text, onComplete) {
  const [length, setLength] = useState(() =>
    window.matchMedia('(prefers-reduced-motion: reduce)').matches ? text.length : 0,
  )
  const finished = length >= text.length

  useEffect(() => {
    if (finished) {
      onComplete()
      return
    }
    const media = window.matchMedia('(prefers-reduced-motion: reduce)')
    const skip = () => { if (media.matches) setLength(text.length) }
    media.addEventListener('change', skip)
    const batch = Math.max(3, Math.ceil(text.length / 180))
    const timer = window.setInterval(() => {
      setLength((current) => {
        let next = Math.min(text.length, current + batch)
        // Avoid splitting UTF-16 surrogate pairs.
        if (next < text.length && /[\uD800-\uDBFF]/.test(text[next - 1])) next += 1
        return next
      })
    }, 24)
    return () => {
      window.clearInterval(timer)
      media.removeEventListener('change', skip)
    }
  }, [text, finished, onComplete])

  return { visibleText: text.slice(0, length), skip: () => setLength(text.length) }
}
